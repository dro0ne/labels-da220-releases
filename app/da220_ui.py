"""DA220 USB print and settings routes."""
import json
import re
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
ROUTES = ('/_tsc/usb-print', '/_tsc/usb-status', '/_tsc/usb-cancel')


class Job:
    def __init__(self, token):
        self.token = token
        self.cancel = threading.Event()
        self.sent = self.printed = 0
        self.stage = 'prepare'
        self.message = ''

        self.incoming = threading.Condition()
        self.pages = []
        self.count = self.bytes_received = 0

    def begin(self, job):
        pages = job['pages']
        count = job.get('count', len(pages))
        if (type(count) is not int or type(pages) is not list or
                not 1 <= len(pages) <= count <= 1000):
            raise ValueError('Некорректное количество этикеток.')
        with self.incoming:
            self.pages = list(pages)
            self.bytes_received = sum(map(len, pages))
            self.count = count

    def append(self, index, png):
        with self.incoming:
            if self.cancel.is_set() or self.stage in ('driver','error','done','cancelled'):
                return self.snapshot()
            if not self.count:
                return dict(stage='waiting')
            if (type(index) is not int or index != len(self.pages) or
                    index >= self.count or not isinstance(png,str)):
                raise ValueError('Нарушен порядок этикеток.')
            if self.bytes_received + len(png) > 63000000:
                raise ValueError('Разделите задание на несколько частей.')
            self.bytes_received += len(png)
            self.pages.append(png)
            self.incoming.notify()
            return dict(stage='accepted')

    def take(self, index):
        deadline = time.monotonic() + 30
        with self.incoming:
            while len(self.pages) <= index and not self.cancel.is_set():
                if time.monotonic() > deadline:
                    raise TimeoutError('Не получена следующая этикетка. Проверьте уже напечатанные.')
                self.incoming.wait(.08)
            if self.cancel.is_set():
                return None
            png, self.pages[index] = self.pages[index], None
            return png

    def snapshot(self):
        return dict(stage=self.stage, sent=self.sent, printed=self.printed,
                    message=self.message, usb=True)


def save_settings(app, cfg):
    path = app.CONFIG
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.settings.tmp')
    tmp.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def options(app, data):
    if getattr(app, 'utility', None) and app.utility.poll() is None:
        raise ValueError('Закройте окно утилиты TSC и обновите настройки.')
    cfg = app.settings()
    if data:
        mode = data['mode']
        distance = data['distance']
        up = data['up']
        if (mode not in ('native', 'manual', 'none', 'cutter', 'cut_each')
                or type(distance) not in (int, float) or not 0 <= distance <= 100
                or type(up) not in (int, float) or not -5 <= up <= 5):
            raise ValueError('Проверьте параметры подачи и смещения')
        if 'offset' in data:
            value = data['offset']
            if type(value) not in (int, float) or not -5 <= value <= 5:
                raise ValueError('Поправка реза должна быть в пределах 5 мм.')
            cfg['offset'] = round(value * 8) / 8
        if 'print' in data:
            params = data['print']
            if [cfg['width'], cfg['height']] != params['size']:
                raise ValueError('Размер изменился. Обновите настройки DA220.')
            for field, low, high in [('density', 0, 15), ('speed', 2, 6), ('gap', 0, 25)]:
                value = params[field]
                if (type(value) not in (int, float) or not low <= value <= high or
                        (field != 'gap' and value != int(value))):
                    raise ValueError('Проверьте плотность, скорость и зазор.')
                cfg[field] = value if field == 'gap' else int(value)
            if params['media'] not in ('gap', 'bline', 'continuous') or type(params['rotate180']) is not bool:
                raise ValueError('Проверьте тип ленты и направление.')
            cfg.update(media=params['media'],rotate180=params['rotate180'])
            for preset in cfg.get('presets', {}).values():
                if [preset.get('width'),preset.get('height')] == params['size']:
                    for key in ('density','speed','media','gap'):
                        preset[key] = cfg[key]
        action = 'cutter' if mode in ('cutter', 'cut_each') else 'none' if mode == 'none' else 'tear'
        cfg.update(usb_profile_initialized=True, after_mode=action, cut_each=mode == 'cut_each',
                   tear_method='manual' if mode == 'manual' else 'native',
                   tear_distance=distance, artwork_up_mm=up)
        save_settings(app, cfg)
    mode = cfg.get('after_mode', 'none')
    if mode == 'tear':
        mode = 'manual' if cfg.get('tear_method') == 'manual' else 'native'
    if mode == 'cutter' and cfg.get('cut_each') is True:
        mode = 'cut_each'
    return dict(printer=cfg.get('printer','TSC DA220'), mode=mode, distance=cfg.get('tear_distance', 43),
                up=cfg.get('artwork_up_mm', 0), gap=cfg.get('gap', 0),
                media=cfg.get('media', 'gap'), offset=cfg.get('offset',0),
                size=[cfg['width'],cfg['height']], speed=cfg['speed'],
                density=cfg['density'], rotate180=cfg.get('rotate180',False))


def attach(app):
    import da220_print
    base = app.Handler

    class Handler(base):
        def do_GET(self):
            if (self.headers.get('Host') == app.HOST and
                    urlsplit(self.path).path == '/_tsc/print.js'):
                # A new editor window can reuse the previous local server.
                # Always serve the installed UI, including after a quick reopen.
                script = (ROOT / 'print.js').read_bytes().replace(b'__LOCAL_KEY__', app.KEY.encode())
                return self.reply(200, script, 'text/javascript; charset=utf-8')
            return super().do_GET()

        def do_POST(self):
            if self.path not in (*ROUTES, '/_tsc/usb-options', '/_tsc/usb-check', '/_tsc/usb-page'):
                return super().do_POST()
            token = self.headers.get('X-Print-Id', '')
            if (self.headers.get('Host') != app.HOST or self.headers.get('Origin') != app.URL or
                    self.headers.get('X-Label-Key') != app.KEY or
                    not re.fullmatch('[a-fA-F0-9-]{36}', token)):
                return self.send_error(403)
            if self.path in ('/_tsc/usb-options', '/_tsc/usb-check'):
                length = self.headers.get('Content-Length', '')
                if not length.isdecimal() or int(length) > 1024:
                    return self.send_error(400)
                if not app.lock.acquire(False):
                    return self.reply(409, dict(message='Дождитесь окончания печати.'))
                try:
                    self.connection.settimeout(5)
                    data = json.loads(self.rfile.read(int(length)) or b'{}')
                    result = options(app, data if self.path.endswith('options') else {})
                    if self.path.endswith('check'):
                        result['status'] = da220_print.diagnose(app)
                except Exception as exc:
                    return self.reply(422, dict(message=str(exc)[:180]))
                finally:
                    app.lock.release()
                return self.reply(200, result)
            if self.path == '/_tsc/usb-page':
                length = self.headers.get('Content-Length', '')
                if (self.headers.get_content_type() != 'application/json' or
                        not length.isdecimal() or not 0 < int(length) <= 64 * 1024 * 1024):
                    return self.send_error(400)
                self.connection.settimeout(10)
                try:
                    page = json.loads(self.rfile.read(int(length)))
                    state = getattr(self.server, 'da220', None)
                    if state and state.token == token:
                        result = state.append(page['index'], page['png'])
                    else:
                        result = dict(stage='waiting')
                except (KeyError, ValueError, TypeError) as exc:
                    return self.reply(422,dict(message=str(exc)[:180]))
                return self.reply(200,result)
            if self.path != ROUTES[0]:
                if self.headers.get('Content-Length') != '0':
                    return self.send_error(400)
                with self.server.guard:
                    state = getattr(self.server, 'da220', None)
                    if state and state.token == token:
                        if self.path == ROUTES[2]:
                            state.cancel.set()
                        result = state.snapshot()
                    else:
                        result = dict(stage='waiting')
                        if self.path == ROUTES[2]:
                            # Stop can race the arrival of the initial POST.
                            self.server.da220_stop = token
                return self.reply(200, result)

            length = self.headers.get('Content-Length', '')
            if (self.headers.get_content_type() != 'application/json' or not length.isdecimal()
                    or not 0 < int(length) <= 64 * 1024 * 1024):
                return self.reply(413, dict(message='Разделите задание на несколько частей.'))
            if not app.lock.acquire(False):
                return self.reply(409, dict(message='Дождитесь окончания текущей операции.'))
            try:
                with self.server.guard:
                    old = getattr(self.server, 'da220', None)
                    duplicate = old and old.token == token
                    if not duplicate:
                        state = self.server.da220 = Job(token)
                        if getattr(self.server, 'da220_stop', '') == token:
                            state.cancel.set()
                if duplicate:
                    return self.reply(200, old.snapshot())
                try:
                    self.connection.settimeout(30)
                    job = json.loads(self.rfile.read(int(length)))
                    state.begin(job)
                    state.stage = ('cancelled' if state.cancel.is_set() else
                                   da220_print.print_job(app, job, state))
                except Exception as exc:
                    state.message = str(exc)[:230]
                    state.stage = 'error'
                with state.incoming:
                    state.pages.clear()
                return self.reply(200, state.snapshot())
            finally:
                app.lock.release()

    app.Handler = Handler


