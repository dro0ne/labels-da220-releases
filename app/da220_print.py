"""DA220 USB printing. Keep the queue on the host. One PRINT per acknowledgement."""
import base64
import json
import re
import secrets
import struct
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
import time
from pathlib import Path

from label_bitmap import bitmap


def query(port, command):
    port.write(command, timeout=2)
    result = port.read(timeout=.7, idle=.015)
    # ESC !? is binary. 0x20 means printing and is also ASCII space.
    return result if command == b'\x1b!?' else result.rstrip(b'\r\n')


def ready(port, usb):
    status = query(port, b'\x1b!?')
    if status != b'\0':
        raise ValueError('DA220 — ' + usb.decode_status(status))


def confirm(port, usb, tag, state):
    # OUT is processed before the motor stops. Only a tagged SET RESPONSE
    # frame with a successful print count is a real label completion.
    deadline = time.monotonic() + 15
    response = re.compile(rb'\{([0-9A-Fa-f]{2}),(\d+),' + tag + rb'\}')
    buf = b''
    while time.monotonic() < deadline:
        buf = (buf + port.read(timeout=.12, idle=.008))[-1024:]
        for frame in response.finditer(buf):
            status = int(frame[1], 16)
            if status == 0 and int(frame[2]) == 1:
                return
            if status not in (0, 0x20):
                raise OSError('DA220 — ' + usb.decode_status(bytes([status])))
        if state.cancel.is_set():
            state.message = 'Заканчивается уже начатая этикетка'
    raise TimeoutError('Нет подтверждения от DA220. Проверьте последнюю этикетку перед повтором.')


def saved_feed(port, cfg):
    """Do not pull a roll backwards after a reset, calibration or external feed."""
    dots = cfg.get('fed_dots', 0)
    if type(dots) is not int or not 0 < dots <= 900:
        return 0
    recorded = cfg.get('mileage')
    if not recorded or query(port, b'OUT TSCFED\r\n') != str(dots).encode():
        return 0
    return dots if mileage(port) == recorded else 0


def mileage(port):
    return query(port, b'OUT GETSETTING$("SYSTEM","RECORD","MILAGE")\r\n').decode('ascii')


def save_position(app, dots, distance):
    # Preserve the selected profile, media type, templates and utility settings.
    cfg = app.settings()
    cfg.update(fed_dots=dots, mileage=distance)
    path = app.CONFIG
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.position.tmp')
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def finish_feed(port, app, usb, dots):
    if not dots:
        return
    before = mileage(port)
    port.write(f'FEED {dots}\r\nTSCFED={dots}\r\n'.encode(), timeout=2)
    # FEED has no SET RESPONSE frame. Require movement and two stable readings
    # with an idle motor before saving the position for the next job.
    previous = None
    end = time.monotonic() + 6
    while time.monotonic() < end:
        time.sleep(.12)
        status = query(port, b'\x1b!?')
        if status == b'\x20':
            continue
        if status != b'\0':
            raise OSError('DA220 — ' + usb.decode_status(status))
        distance = mileage(port)
        if distance.isdigit() and distance != before and distance == previous:
            save_position(app, dots, distance)
            return
        previous = distance
    raise OSError('Не удалось подтвердить подачу к кромке. Проверьте положение ленты.')


def transmit(app, usb, port, cfg, pages, total, state, check_queue):
    ready(port, usb)
    if query(port, b'OUT GETSETTING$("SYSTEM","INFORMATION","MODEL")\r\n').upper() != b'DA220':
        raise ValueError('Не удалось подтвердить модель DA220 на USB.')
    back = saved_feed(port, cfg)
    native = cfg['after_mode'] == 'tear' and cfg.get('tear_method') != 'manual'
    # A host job uses one PRINT per label. Arm BATCH on the last PRINT
    # only, otherwise even a batch cutter would cut after every page.
    cutter = cfg['after_mode'] == 'cutter'
    cut_each = cutter and cfg.get('cut_each') is True
    late_cut = cutter and not cut_each and total > 1
    header = app.cmd.tspl_header(dict(cfg, after_mode='none') if late_cut else cfg).encode('ascii')
    if cut_each:
        header = header.replace(b'SET CUTTER BATCH', b'SET CUTTER 1')
    if native:
        # TEAR is a printer-managed motion. Do not mix it with manual FEED.
        header = header.replace(b'SET TEAR OFF\r\n', b'SET TEAR ON\r\n')
        if b'SET TEAR ON\r\n' not in header:
            header += b'SET TEAR ON\r\n'
    if back:
        header = f'BACKFEED {back}\r\n'.encode() + header
    header += b'TSCFED=0\r\n'
    state.stage = 'usb'
    state.message = 'DA220 · Печать по USB'
    enabled = False
    try:
        for i in range(total):
            if state.cancel.is_set():
                break
            image = pages(i)
            if state.cancel.is_set():
                break
            check_queue()
            if state.cancel.is_set():
                break
            tag = secrets.token_hex(4).upper().encode()
            setup = header if not i else b''
            if late_cut and i + 1 == total:
                setup = app.cmd.tspl_header(cfg).encode('ascii')
            packet = setup + b'SET RESPONSE "' + tag + b'",ON\r\n' + image
            # The bitmap is harmless until PRINT is sent. Check cancellation
            # again after the USB transfer and before committing the page.
            enabled = True
            port.write(packet, timeout=5)
            if not i and cfg.get('fed_dots'):
                save_position(app, 0, '')
            if state.cancel.is_set():
                break
            port.write(b'PRINT 1,1\r\n', timeout=2)
            state.sent = i + 1
            confirm(port, usb, tag, state)
            state.printed = i + 1
    finally:
        if enabled:
            port.write(b'SET RESPONSE OFF\r\n', timeout=2)
    feed = 0 if native else app.cmd.tear_feed_dots(cfg)
    if state.printed and feed:
        check_queue()
        state.message = 'Подача к кромке для отрыва'
        finish_feed(port, app, usb, feed)
    state.message = ''
    return 'done' if state.printed == total else 'cancelled'


def device(app):
    path = str(app.TSC / 'src')
    if path not in sys.path:
        sys.path.insert(0, path)
    import tsc_usb as usb
    devices = usb.find_devices()
    if len(devices) != 1:
        raise ValueError('Для печати по USB подключите один TSC DA220.')
    return usb, devices[0]


def diagnose(app):
    api = app.driver()
    name = app.find(app.settings())
    handle = api.OpenPrinter(name)
    try:
        app.ready(api, handle)
        if not api.GetPrinter(handle, 2)['pPortName'].upper().startswith('USB'):
            raise ValueError('Выберите DA220, подключённый по USB.')
        usb, path = device(app)
        with usb.UsbPrinter(path) as port:
            port.read(timeout=.05, idle=.01)
            ready(port, usb)
            if query(port, b'OUT GETSETTING$("SYSTEM","INFORMATION","MODEL")\r\n').upper() != b'DA220':
                raise ValueError('Не удалось определить DA220.')
            mode = query(port, b'OUT GETSETTING$("CONFIG","TSPL","PRINT MODE")\r\n').decode('ascii')
            mode = {'TEAR OFF': 'отрыв рукой', 'NONE': 'без автоподачи',
                    'CUT OFF': 'резак', 'CUTTER': 'резак'}.get(mode, mode)
            return f'DA220 готов · Очередь пуста · Режим принтера сейчас — {mode}'
    finally:
        api.ClosePrinter(handle)


def print_usb(app, job, state, api, handle):
    name, pages = job['printer'], job['pages']
    w, h, copies = (job[k] for k in ('w', 'h', 'copies'))
    count = job.get('count', len(pages))
    if (not all(type(v) is int for v in (w, h, copies)) or
            not (1 <= w <= 108 and 1 <= h <= 297 and 1 <= copies <= 99) or
            type(pages) is not list or type(count) is not int or
            not 1 <= len(pages) <= count or not 1 <= count * copies <= 1000):
        raise ValueError('Проверьте размер этикеток и количество копий')
    # A resumed job can end partway through its last rotated copy.
    remaining = job.get('remaining', count * copies)
    if type(remaining) is not int or not (copies - 1) * count < remaining <= count * copies:
        raise ValueError('Некорректный остаток тиража.')
    if getattr(app, "utility", None) and app.utility.poll() is None:
        raise ValueError('Сохраните настройки TSC и закройте окно утилиты перед печатью.')
    cfg = app.settings()
    if name != app.find(cfg):
        raise ValueError('Выберите тот же DA220, что и в настройках TSC.')
    current = (cfg.get('width'), cfg.get('height')) == (w, h)
    checked = app.profile(f'{w}x{h}', dict(cfg, presets={}) if current else cfg)
    checked.update(fed_dots=cfg.get('fed_dots', 0), mileage=cfg.get('mileage', ''))
    cfg = checked
    if cfg.get('after_mode') not in ('tear', 'none', 'cutter'):
        raise ValueError('Проверьте режим после печати в настройках TSC.')
    usb, path = device(app)
    if state.cancel.is_set():
        return 'cancelled'
    if not state.count:
        state.begin(job)

    def check_queue():
        app.ready(api, handle)

    check_queue()
    # Only the host works ahead. USB gets at most one committed label.
    # Convert the next PNG during motor movement, including the first USB
    # status check, and reuse packed bitmaps on later copies.
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(1) as worker:
        path_png = Path(tmp) / 'page.png'
        cache = {}
        def prepare(i):
            page = state.take(i)
            if page is None:
                return None
            data = base64.b64decode(page, validate=True)
            if (not data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR')
                    or struct.unpack('>II', data[16:24]) != (w * 8, h * 8)):
                raise ValueError('Неверный размер изображения')
            path_png.write_bytes(data)
            return bitmap(path_png, w, h, cfg)

        pending = worker.submit(prepare, 0)
        def image(i):
            nonlocal pending
            if i >= count:
                return cache[i % count]
            data = pending.result()
            if data is not None and not state.cancel.is_set():
                if copies > 1:
                    cache[i] = data
                if i + 1 < count:
                    pending = worker.submit(prepare, i + 1)
            return data

        try:
            with usb.UsbPrinter(path) as port:
                port.read(timeout=.025, idle=.005)
                return transmit(app, usb, port, cfg, image, remaining, state, check_queue)
        except Exception:
            state.cancel.set()
            raise


def print_job(app, job, state):
    """Select the USB device only for a locally installed DA220 queue."""
    name = job.get('printer', '')
    if not re.search(r'(?i)DA[\s_-]*220(?!\d)', name) or name not in app.printers():
        raise ValueError('Выберите подключённый TSC DA220')
    api = app.driver()
    handle = api.OpenPrinter(name)
    try:
        info = api.GetPrinter(handle, 2)
        if not (info['pPortName'].upper().startswith('USB') and
                re.search(r'(?i)DA[\s_-]*220(?!\d)', info['pDriverName'])):
            return 'driver'
        return print_usb(app, job, state, api, handle)
    finally:
        api.ClosePrinter(handle)
