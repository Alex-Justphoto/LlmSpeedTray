"""Готовит иллюстрации для статьи на Хабре.

Три картинки:
1. habr-tray.png   — значки всех четырёх состояний (раздел «Иконка»)
2. habr-window.png — окно настроек (раздел «Что в итоге»)
3. habr-log.png    — фрагмент лога с подсветкой tg/tg_3s (раздел «Где метрика»)

Хабр принимает PNG, поэтому всё в PNG с тёмным или светлым фоном.
"""
import ctypes
import ctypes.wintypes as wt
import os
import re
import sys
import tkinter as tk
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import llmspeed_tray as app

OUT = os.path.dirname(os.path.abspath(__file__))
user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    user32.SetProcessDPIAware()


class BIH(ctypes.Structure):
    _fields_ = [("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32),
                ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
                ("biBitCount", ctypes.c_uint16), ("biCompression", ctypes.c_uint32),
                ("biSizeImage", ctypes.c_uint32), ("biXPelsPerMeter", ctypes.c_int32),
                ("biYPelsPerMeter", ctypes.c_int32), ("biClrUsed", ctypes.c_uint32),
                ("biClrImportant", ctypes.c_uint32)]


def grab_window(hwnd):
    r = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    hdc = user32.GetWindowDC(hwnd)
    mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)
    buf = ctypes.create_string_buffer(w * h * 4)
    bi = BIH(ctypes.sizeof(BIH), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, hdc)
    return img


# ---------- 1. значки состояний ----------
def make_states():
    states = [("gen", "42", "генерация", "tg_3s"), ("pp", "pp", "обработка промпта", "pp"),
              ("idle", "–", "простой", "—"), ("off", "–", "лог не найден", "—")]
    cell_w, cell_h = 230, 230
    W, H = cell_w * len(states), cell_h
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(canvas)
    f_main = app._font(21)
    f_sub = app._font(17)

    for i, (phase, text, label, sub) in enumerate(states):
        # значок крупно, с «пиксельным» увеличением — видно, что это 16px
        small = app.make_icon(text, app.ICON_COLORS[phase])
        big = small.resize((112, 112), Image.NEAREST)
        x = i * cell_w + (cell_w - 112) // 2
        canvas.paste(big, (x, 34), big)

        bbox = d.textbbox((0, 0), label, font=f_main)
        d.text((i * cell_w + (cell_w - (bbox[2] - bbox[0])) // 2, 163), label,
               font=f_main, fill=(30, 30, 30))

        if sub != "—":
            bbox2 = d.textbbox((0, 0), sub, font=f_sub)
            d.text((i * cell_w + (cell_w - (bbox2[2] - bbox2[0])) // 2, 193), sub,
                   font=f_sub, fill=(130, 130, 130))

    path = os.path.join(OUT, "habr-tray.png")
    canvas.save(path, "PNG", optimize=True)
    print("1/3 значки:", path, canvas.size, "%.0f КБ" % (os.path.getsize(path) / 1024))


# ---------- 2. окно настроек ----------
def make_window():
    cfg = app.ConfigStore()
    st = app.State()
    root = tk.Tk()
    root.withdraw()
    i18n = app.I18n("ru")
    win = app.open_settings(root, cfg, st, lambda s: None, i18n)
    win.update()
    hwnd = user32.GetAncestor(win.winfo_id(), 2)
    img = grab_window(hwnd)
    win.destroy()
    root.quit()

    # на белом фоне с рамкой и тенью, чтобы на Хабре смотрелось как скриншот
    from PIL import ImageFilter
    pad = 28
    W, H = img.width + pad * 2, img.height + pad * 2
    canvas = Image.new("RGBA", (W, H), (240, 242, 245, 255))

    # мягкая тень: рисуем на отдельном слое с запасом, чтобы размытие не срезалось
    sh = Image.new("RGBA", (W + 80, H + 80), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((40 + pad, 40 + pad + 6, 40 + pad + img.width,
                          40 + pad + img.height + 6),
                         radius=6, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    canvas.alpha_composite(sh.crop((40, 40, 40 + W, 40 + H)))

    # тонкая рамка вокруг окна
    canvas.paste(img, (pad, pad))
    bd = ImageDraw.Draw(canvas)
    bd.rectangle((pad - 1, pad - 1, pad + img.width, pad + img.height),
                 outline=(205, 210, 218, 255))
    canvas = canvas.convert("RGB")

    path = os.path.join(OUT, "habr-window.png")
    canvas.save(path, "PNG", optimize=True)
    print("2/3 окно:", path, canvas.size, "%.0f КБ" % (os.path.getsize(path) / 1024))


# ---------- 3. фрагмент лога с подсветкой ----------
def make_log():
    lines = [
        ("[2026-12-12 21:45:41][DEBUG] 29.01.917.452 I slot print_timing: id  1 | task 5490 | "
         "n_gen =   1882, tg =  29.44 t/s, tg_3s =  31.50 t/s", True),
        ("[2026-12-12 21:45:44][DEBUG] 29.04.990.267 I slot print_timing: id  1 | task 5490 | "
         "n_gen =   1971, tg =  29.42 t/s, tg_3s =  28.96 t/s", True),
        ("[2026-12-12 21:45:47][DEBUG] 29.07.998.903 I slot print_timing: id  1 | task 5490 | "
         "n_gen =   2072, tg =  29.60 t/s, tg_3s =  33.57 t/s", True),
    ]
    mono = None
    for cand in (r"C:\Windows\Fonts\consola.ttf", r"C:\Windows\Fonts\cour.ttf"):
        try:
            mono = ImageFont.truetype(cand, 15)
            break
        except Exception:
            continue
    if mono is None:
        mono = app._font(15)

    pad_x, pad_y, line_h = 18, 14, 23
    # ширину считаем по самой длинной строке
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    widths = [tmp.textbbox((0, 0), t, font=mono)[2] for t, _ in lines]
    W = int(max(widths)) + pad_x * 2
    H = len(lines) * line_h + pad_y * 2
    canvas = Image.new("RGB", (W, H), (30, 34, 42))
    d = ImageDraw.Draw(canvas)

    for i, (text, _) in enumerate(lines):
        y = pad_y + i * line_h
        # базовый цвет
        d.text((pad_x, y), text, font=mono, fill=(171, 178, 191))
        # подсветить tg и tg_3s
        for m in re.finditer(r"tg = *[\d.]+ t/s", text):
            prefix = text[:m.start()]
            x0 = pad_x + tmp.textbbox((0, 0), prefix, font=mono)[2]
            d.text((x0, y), m.group(), font=mono, fill=(106, 190, 120))   # зелёный
        for m in re.finditer(r"tg_3s = *[\d.]+ t/s", text):
            prefix = text[:m.start()]
            x0 = pad_x + tmp.textbbox((0, 0), prefix, font=mono)[2]
            d.text((x0, y), m.group(), font=mono, fill=(94, 160, 235))    # синий

    path = os.path.join(OUT, "habr-log.png")
    canvas.save(path, "PNG", optimize=True)
    print("3/3 лог:", path, canvas.size, "%.0f КБ" % (os.path.getsize(path) / 1024))


make_states()
make_window()
make_log()
