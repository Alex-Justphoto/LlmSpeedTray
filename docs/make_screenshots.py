"""Готовит картинки для README и постов: скриншот окна + полоса состояний.

Использует настоящие скриншоты программы, наложенные на аккуратный фон,
чтобы в README и постах они выглядели как рекламные, а не как «скрин с монитора».
"""
import ctypes
import ctypes.wintypes as wt
import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import llmspeed_tray as app
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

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


# ---------- 1. окно настроек ----------
cfg = app.ConfigStore()
st = app.State()
root = tk.Tk()
root.withdraw()
i18n = app.I18n("en")
win = app.open_settings(root, cfg, st, lambda s: None, i18n)
win.update()
hwnd = user32.GetAncestor(win.winfo_id(), 2)
settings_img = grab_window(hwnd)
win.destroy()
root.quit()
print("окно настроек:", settings_img.size)


# ---------- 2. полоса из 4 состояний трея ----------
def tray_strip(lang="en"):
    labels = {
        "en": ["generating", "prompt processing", "idle", "log not found"],
        "ru": ["генерация", "обработка", "простой", "лог не найден"],
        "it": ["generazione", "elaborazione prompt", "inattivo", "log non trovato"],
    }[lang]
    states = [("gen", "42", labels[0]), ("pp", "pp", labels[1]),
              ("idle", "–", labels[2]), ("off", "–", labels[3])]
    cell = 200
    W, H = cell * len(states), 210
    strip = Image.new("RGB", (W, H), (15, 23, 42))
    d = ImageDraw.Draw(strip)
    font = app._font(22)
    for i, (phase, text, label) in enumerate(states):
        ic = app.make_icon(text, app.ICON_COLORS[phase]).resize((104, 104), Image.LANCZOS)
        strip.paste(ic, (i * cell + (cell - 104) // 2, 32), ic)
        bbox = d.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        d.text((i * cell + (cell - tw) // 2, 160), label, font=font, fill=(148, 163, 184))
    return strip


strip = tray_strip()
print("полоса:", strip.size)


# ---------- 3. hero-картинка для README ----------
def hero(settings, strip_img):
    """Тёмный фон, окно настроек с тенью, под ним полоса состояний."""
    # окно крупнее — в README оно должно читаться
    scale = 1.35
    settings = settings.resize(
        (int(settings.width * scale), int(settings.height * scale)), Image.LANCZOS)

    pad = 40
    W = max(settings.width, strip_img.width) + pad * 2
    H = settings.height + strip_img.height + pad * 2 + 24
    bg = Image.new("RGB", (W, H), (15, 23, 42))

    # мягкая подсветка за окном
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cy = pad + settings.height // 2
    gd.ellipse((W // 2 - 420, cy - 260, W // 2 + 420, cy + 260), fill=(59, 130, 246, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    bg = Image.alpha_composite(bg.convert("RGBA"), glow).convert("RGB")

    # тень под окном
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sx = (W - settings.width) // 2
    sd.rounded_rectangle((sx - 8, pad - 4, sx + settings.width + 8, pad + settings.height + 16),
                         radius=20, fill=(0, 0, 0, 160))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    bg = Image.alpha_composite(bg.convert("RGBA"), shadow).convert("RGB")

    bg.paste(settings, (sx, pad))

    # полоса состояний по центру под окном
    sx2 = (W - strip_img.width) // 2
    bg.paste(strip_img, (sx2, pad + settings.height + 24))
    return bg


hero_img = hero(settings_img, strip)
hero_path = os.path.join(OUT, "screenshot.png")
hero_img.save(hero_path, "PNG", optimize=True)
print("hero:", hero_path, hero_img.size, "%.0f КБ" % (os.path.getsize(hero_path) / 1024))

strip_path = os.path.join(OUT, "tray-states.png")
strip.save(strip_path, "PNG", optimize=True)
print("полоса EN:", strip_path, "%.0f КБ" % (os.path.getsize(strip_path) / 1024))

strip_ru = tray_strip("ru")
strip_ru_path = os.path.join(OUT, "tray-states-ru.png")
strip_ru.save(strip_ru_path, "PNG", optimize=True)
print("полоса RU:", strip_ru_path, "%.0f КБ" % (os.path.getsize(strip_ru_path) / 1024))

strip_it = tray_strip("it")
strip_it_path = os.path.join(OUT, "tray-states-it.png")
strip_it.save(strip_it_path, "PNG", optimize=True)
print("полоса IT:", strip_it_path, "%.0f КБ" % (os.path.getsize(strip_it_path) / 1024))
