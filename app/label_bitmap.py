"""Convert the editor's 8 dots/mm PNG to TSPL with Windows' own PNG decoder."""
import ctypes as c
from functools import lru_cache


class Startup(c.Structure):
    _fields_ = [('version', c.c_uint), ('callback', c.c_void_p),
                ('no_thread', c.c_int), ('no_codecs', c.c_int)]


class Pixels(c.Structure):
    _fields_ = [('width', c.c_uint), ('height', c.c_uint), ('stride', c.c_int),
                ('format', c.c_int), ('data', c.c_void_p), ('reserved', c.c_size_t)]


def check(status):
    if status:
        raise ValueError(f'Не удалось прочитать изображение этикетки (GDI+ {status})')


@lru_cache(maxsize=1)
def graphics():
    import atexit
    lib = c.WinDLL('gdiplus')
    token = c.c_size_t()
    check(lib.GdiplusStartup(c.byref(token), c.byref(Startup(1)), None))
    atexit.register(lib.GdiplusShutdown, token)
    return lib


def bitmap(path, w, h, settings):
    """w and h in mm. Each byte represents eight pixels, MSB first, 1 = white."""
    lib = graphics()
    image = c.c_void_p()
    check(lib.GdipCreateBitmapFromFile(c.c_wchar_p(str(path)), c.byref(image)))
    try:
        px = Pixels()
        # Read ARGB (little-endian BGRA) and composite transparency onto white.
        check(lib.GdipBitmapLockBits(image, None, 1, 0x26200A, c.byref(px)))
        try:
            if (px.width, px.height) != (w * 8, h * 8):
                raise ValueError('Размер картинки не совпадает с форматом этикетки')
            raw = b''.join(c.string_at(px.data + y * px.stride, px.width * 4)
                           for y in range(px.height))
        finally:
            lib.GdipBitmapUnlockBits(image, c.byref(px))
    finally:
        lib.GdipDisposeImage(image)

    level = int(settings.get('threshold', 150))
    invert = bool(settings.get('invert', False))
    dither = settings.get('dither', False)
    # The editor usually renders opaque grayscale. Its channels are identical,
    # so the luminance formula reduces exactly to one byte lookup per pixel.
    blue, green, red, alpha = raw[0::4], raw[1::4], raw[2::4], raw[3::4]
    if not dither and blue == green == red and alpha.count(255) == len(alpha):
        table = bytes(48 + ((v >= level) ^ invert) for v in range(256))
        bits = blue.translate(table)
    else:
        matrix = (0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5)
        bits = bytearray(len(raw) // 4)
        for i, (b, g, r, a) in enumerate(zip(blue, green, red, alpha)):
            grey = (77 * r + 150 * g + 29 * b) >> 8
            if a != 255:
                grey = 255 - (255 - grey) * a // 255
            threshold = (matrix[(i // px.width % 4) * 4 + i % 4] * 16 + 8 if dither else level)
            bits[i] = 48 + ((grey >= threshold) ^ invert)
    packed = int(bits, 2).to_bytes(len(bits) // 8, 'big')
    # Move the artwork, without moving the gap sensor or changing the tear position.
    rows = round(settings.get('artwork_up_mm', 0) * 8)
    if not -40 <= rows <= 40:
        raise ValueError('Смещение печати должно быть в пределах 5 мм.')
    pad = b'\xff' * (abs(rows) * w)
    if rows > 0:
        packed = packed[len(pad):] + pad
    elif rows < 0:
        packed = pad + packed[:-len(pad)]
    return f'CLS\r\nBITMAP 0,0,{w},{h * 8},0,'.encode() + packed + b'\r\n'
