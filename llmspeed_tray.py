#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LlmSpeed_Tray — скорость генерации токенов LM Studio в системном трее Windows.

Источник данных: серверный лог LM Studio (server-logs/*.log), строки вида
    slot print_timing: id 1 | task 5490 | n_gen = 342, tg = 27.20 t/s, tg_3s = 26.00 t/s
Чтение файла — полностью пассивное: на сервер НЕ отправляется ни один запрос.
Опционально (по умолчанию выключено) можно раз в N секунд делать безобидный
GET <server>/api/v0/models, чтобы показать модель и доступность сервера.
"""

import os
import re
import sys
import json
import time
import queue
import ctypes
import threading
import urllib.request

from PIL import Image, ImageDraw, ImageFont

APP_NAME = "LlmSpeedTray"
APP_VERSION = "1.0"
APP_EMAIL = "alexsheady@gmail.com"
MUTEX_NAME = "Local\\LlmSpeedTray_SingleInstance"

FROZEN = getattr(sys, "frozen", False)
APP_DIR = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
CONFIG_PATH = os.path.join(APP_DIR, "config.json")
PID_PATH = os.path.join(APP_DIR, "running.pid")

DEFAULTS = {
    "server_url": "http://127.0.0.1:1234",
    "log_dir": os.path.join(os.path.expanduser("~"), ".lmstudio", "apps", "bionic", "server-logs"),
    "api_check": False,
    "api_interval": 5,
    "idle_timeout": 6.0,
    "language": "en",
}

DEFAULT_LOG_SUFFIX = os.path.join(".lmstudio", "apps", "bionic", "server-logs")


def repair_log_dir(path):
    """Если путь логов из конфига указывает на чужого пользователя
    (например C:\\Users\\Alex\\... на другой машине), подставляет актуальный
    домашний каталог из системы. Возвращает (новый_путь, был_ли_изменён)."""
    if not path:
        return os.path.join(os.path.expanduser("~"), DEFAULT_LOG_SUFFIX), True

    norm = path.replace("/", "\\")
    marker = "\\users\\"
    low = norm.lower()
    idx = low.find(marker)
    suffix = None

    if idx >= 0:
        rest = norm[idx + len(marker):]
        parts = rest.split("\\", 1)
        suffix = parts[1] if len(parts) > 1 else ""
    elif norm.lower().endswith(DEFAULT_LOG_SUFFIX.lower()):
        suffix = ""

    if suffix is None:
        return path, False          # нестандартный путь — не трогаем

    home = os.path.expanduser("~")
    owner = ""
    if idx >= 0:
        owner = norm[idx + len(marker):].split("\\", 1)[0]
    new_path = os.path.join(home, suffix) if suffix else home

    if owner and owner.lower() == os.path.basename(home).lower():
        return path, False          # свой пользователь — всё верно
    if os.path.isdir(path):
        return path, False          # старый путь реально существует — уважаем его
    return new_path, True


RE_TG = re.compile(r"tg\s*=\s*([0-9.]+)\s*t/s,\s*tg_3s\s*=\s*([0-9.]+)\s*t/s")
RE_PP = re.compile(r"prompt processing.*?([0-9.]+) tokens per second")
RE_EVAL = re.compile(r"eval time\s*=.*?([0-9.]+) tokens per second")
RE_MODEL = re.compile(r"\]\[INFO\]\[([^\]]{1,120})\]")


# -------------------------------------------------------------- локализация --
LOCALES_DIR = os.path.join(APP_DIR, "locales")


class I18n:
    """Переводы: JSON-файлы в locales/. Русский вынесен из кода полностью."""

    def __init__(self, lang="en"):
        self._lock = threading.Lock()
        self.strings = {}
        self.lang = None
        self.available = {}
        self.set_language(lang)

    def scan(self):
        """Список доступных языков: код -> название (из поля _meta)."""
        found = {}
        for base in self._locale_dirs():
            if not os.path.isdir(base):
                continue
            for fn in sorted(os.listdir(base)):
                if not fn.endswith(".json"):
                    continue
                code = fn[:-5]
                name = code
                try:
                    with open(os.path.join(base, fn), encoding="utf-8") as f:
                        meta = json.load(f).get("_meta") or {}
                    name = meta.get("language_name") or code
                except Exception:
                    pass
                found[code] = name
        return found or {"en": "English"}

    @staticmethod
    def _locale_dirs():
        dirs = [LOCALES_DIR]
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            dirs.append(os.path.join(meipass, "locales"))
        return dirs

    def _load(self, lang):
        for base in self._locale_dirs():
            path = os.path.join(base, "%s.json" % lang)
            if os.path.exists(path):
                try:
                    with open(path, encoding="utf-8") as f:
                        return json.load(f)
                except Exception as exc:
                    log("locale load failed %s: %r" % (path, exc))
        return None

    def set_language(self, lang):
        data = self._load(lang)
        if data is None:                       # неизвестный код — падаем на en
            lang = "en"
            data = self._load("en") or {}
        with self._lock:
            self.lang = lang
            self.strings = data
        self.available = self.scan()
        return lang

    def t(self, key, *args):
        with self._lock:
            s = self.strings.get(key)
        if s is None:                          # ключа нет — показать сам ключ
            s = key
        if args:
            try:
                return s % args
            except Exception:
                return s
        return s


# ---------------------------------------------------------------- конфиг ----
class ConfigStore:
    def __init__(self):
        self._lock = threading.Lock()
        self.data = dict(DEFAULTS)
        needs_save = False
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                self.data.update({k: v for k, v in loaded.items() if k in DEFAULTS})
                fixed, changed = repair_log_dir(self.data.get("log_dir", ""))
                if changed:
                    log("log_dir repaired: %r -> %r" % (self.data.get("log_dir"), fixed))
                    self.data["log_dir"] = fixed
                    needs_save = True
        except Exception:
            pass
        if needs_save:
            self.save()      # сразу записать исправленный путь на диск

    def __getitem__(self, key):
        with self._lock:
            return self.data.get(key, DEFAULTS.get(key))

    def save(self, new_values=None):
        with self._lock:
            if new_values:
                self.data.update({k: v for k, v in new_values.items() if k in DEFAULTS})
            snapshot = dict(self.data)
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(snapshot, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            log("config save failed: %r" % (exc,))
        return snapshot


# ---------------------------------------------------------- общее состояние --
class State:
    def __init__(self):
        self.lock = threading.Lock()
        self.tg = 0.0
        self.tg3 = 0.0
        self.last_gen = 0.0
        self.pp = 0.0
        self.last_pp = 0.0
        self.model = ""
        self.server_ok = None   # None = не проверяли, True/False = результат
        self.log_path = ""
        self.error = ""

    def snapshot(self):
        with self.lock:
            return dict(
                tg=self.tg, tg3=self.tg3, last_gen=self.last_gen,
                pp=self.pp, last_pp=self.last_pp, model=self.model,
                server_ok=self.server_ok, log_path=self.log_path, error=self.error,
            )


# -------------------------------------------------------------- логирование --
DEBUG = "--debug" in sys.argv or os.environ.get("TRAY_TG_DEBUG") == "1"


def log(msg):
    if not DEBUG:
        return
    try:
        with open(os.path.join(APP_DIR, "debug.log"), "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), msg))
    except Exception:
        pass


# ------------------------------------------------------------ чтение логов --
def newest_log(base):
    best = None
    for root, _dirs, files in os.walk(base):
        for fn in files:
            if not fn.endswith(".log"):
                continue
            p = os.path.join(root, fn)
            try:
                m = os.path.getmtime(p)
            except OSError:
                continue
            if best is None or m > best[0]:
                best = (m, p)
    return best[1] if best else None


class LogWatcher(threading.Thread):
    """Хвост лога LM Studio. Никаких сетевых запросов."""

    def __init__(self, cfg, st):
        super().__init__(daemon=True)
        self.cfg = cfg
        self.st = st
        self.stop_evt = threading.Event()
        self.path = None
        self.offset = 0
        self.buf = b""
        self.seen = -1

    def stop(self):
        self.stop_evt.set()

    def run(self):
        while not self.stop_evt.is_set():
            try:
                self.tick()
            except Exception as exc:
                with self.st.lock:
                    self.st.error = repr(exc)
                log("watch error: %r" % (exc,))
            self.stop_evt.wait(0.5)

    # -- один цикл ------------------------------------------------------
    def tick(self):
        base = self.cfg["log_dir"]
        if not base or not os.path.isdir(base):
            self.attach(None)
            return
        try:
            mtime = os.path.getmtime(base)
        except OSError:
            mtime = 0
        if mtime != self.seen:
            self.seen = mtime
        path = newest_log(base)
        if path != self.path:
            self.attach(path)
            return
        if not path:
            return
        with self.st.lock:
            self.st.log_path = path

        size = os.path.getsize(path)
        if size < self.offset:      # файл пересоздан
            self.offset = 0
            self.buf = b""
        if size <= self.offset:
            return
        with open(path, "rb") as f:
            f.seek(self.offset)
            data = f.read(size - self.offset)
        self.offset = size
        if not data:
            return
        self.buf += data
        if len(self.buf) > 2_000_000:
            self.buf = b""
            return
        chunks = self.buf.split(b"\n")
        self.buf = chunks.pop()
        for raw in chunks:
            self.handle(raw.decode("utf-8", "ignore"))

    def attach(self, path):
        """Переключились на (другой) файл лога — встаём на его конец."""
        self.path = path
        self.buf = b""
        self.offset = 0
        if not path:
            return
        with self.st.lock:
            self.st.log_path = path
        try:
            size = os.path.getsize(path)
            fresh = (time.time() - os.path.getmtime(path)) < 5.0
            self.offset = size
            if fresh and size > 0:  # генерация уже идёт — подхватим последнее значение
                with open(path, "rb") as f:
                    f.seek(max(0, size - 65536))
                    tail = f.read().decode("utf-8", "ignore")
                for line in reversed(tail.splitlines()):
                    if not self.st.model:
                        mm = RE_MODEL.search(line)
                        if mm and ("streaming response" in line or "chat completion" in line):
                            with self.st.lock:
                                self.st.model = mm.group(1).strip()
                    if self.st.last_gen:
                        continue
                    m = RE_TG.search(line)
                    if m:
                        with self.st.lock:
                            self.st.tg = float(m.group(1))
                            self.st.tg3 = float(m.group(2))
                            self.st.last_gen = time.time()
        except OSError:
            pass
        log("attached to %s (offset=%d)" % (path, self.offset))

    def handle(self, line):
        if not line:
            return
        m = RE_TG.search(line)
        if m:
            with self.st.lock:
                self.st.tg = float(m.group(1))
                self.st.tg3 = float(m.group(2))
                self.st.last_gen = time.time()
                self.st.error = ""
            return
        if "prompt processing" in line:
            m = RE_PP.search(line)
            if m:
                with self.st.lock:
                    self.st.pp = float(m.group(1))
                    self.st.last_pp = time.time()
            return
        if "eval time" in line:
            m = RE_EVAL.search(line)
            if m:
                with self.st.lock:
                    self.st.tg = float(m.group(1))
                    self.st.last_gen = time.time()
            return
        if "][INFO][" in line and ("streaming response" in line or "chat completion" in line):
            m = RE_MODEL.search(line)
            if m and m.group(1).strip():
                with self.st.lock:
                    self.st.model = m.group(1).strip()


# --------------------------------------------------- опциональный API-опрос --
class ApiProbe(threading.Thread):
    """Только чтение: GET /api/v0/models. По умолчанию выключено в настройках."""

    def __init__(self, cfg, st):
        super().__init__(daemon=True)
        self.cfg = cfg
        self.st = st
        self.stop_evt = threading.Event()

    def stop(self):
        self.stop_evt.set()

    def run(self):
        while not self.stop_evt.is_set():
            interval = float(self.cfg["api_interval"] or 5)
            if self.cfg["api_check"]:
                ok, model = self.probe(self.cfg["server_url"])
                with self.st.lock:
                    self.st.server_ok = ok
                    if model:
                        self.st.model = model
            self.stop_evt.wait(max(1.0, interval))

    @staticmethod
    def probe(url):
        if not url:
            return False, None
        base = url.rstrip("/")
        if not re.match(r"^https?://", base):
            base = "http://" + base
        try:
            req = urllib.request.Request(base + "/api/v0/models", headers={"Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=3) as resp:
                payload = json.loads(resp.read().decode("utf-8", "ignore"))
        except Exception as exc:
            log("probe failed: %r" % (exc,))
            return False, None
        model = None
        for item in (payload.get("data") or []):
            if item.get("state") == "loaded":
                model = item.get("id") or model
                break
        return True, model


# ---------------------------------------------------------------- иконка ----
SIZE = 64
_FONT_CACHE = {}


def _font(size):
    if size in _FONT_CACHE:
        return _FONT_CACHE[size]
    font = None
    for cand in (r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\arialbd.ttf",
                 r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try:
            font = ImageFont.truetype(cand, size)
            break
        except Exception:
            continue
    if font is None:
        font = ImageFont.load_default()
    _FONT_CACHE[size] = font
    return font


def make_icon(text, color):
    """Значок трея: просто цифра скорости в цветном круге. Никакой «иконки программы»."""
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 1, SIZE - 2, SIZE - 2), fill=color)
    n = len(text)
    fs = 40 if n <= 2 else (30 if n == 3 else 24)
    font = _font(fs)
    try:
        bbox = d.textbbox((0, 0), text, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.text(((SIZE - w) / 2 - bbox[0], (SIZE - h) / 2 - bbox[1]), text,
               font=font, fill=(255, 255, 255, 255))
    except Exception:
        d.text((8, 18), text, font=font, fill=(255, 255, 255, 255))
    del d
    return img


ICON_COLORS = {
    "gen": (22, 163, 74, 255),      # зелёный — идёт генерация
    "pp": (217, 119, 6, 255),       # оранжевый — обрабатывается промпт
    "idle": (107, 114, 128, 255),   # серый — простой
    "off": (185, 28, 28, 255),      # красный — сервер/лог недоступны
}


def state_to_tray(st, idle_timeout, i18n=None):
    """Возвращает (текст_на_иконке, фаза, подсказка)."""
    tr = i18n.t if i18n is not None else (lambda k, *a: k)
    now = time.time()
    if now - st["last_gen"] < idle_timeout:
        return str(int(round(st["tg3"]))), "gen", tr("tray_generating", st["tg3"], st["tg"])
    if now - st["last_pp"] < idle_timeout:
        return "pp", "pp", tr("tray_prompt", st["pp"])
    if st["server_ok"] is False or not st["log_path"]:
        return "–", "off", tr("tray_not_found",
                              st["log_path"] or tr("tray_no_log_value"))
    return "–", "idle", tr("tray_idle")


# ------------------------------------------------------------------- tray ---
def build_tray(cfg, st, ui_queue, i18n):
    import pystray

    def on_settings(icon, item):
        ui_queue.put(("settings", None))

    def on_quit(icon, item):
        ui_queue.put(("quit", None))

    menu = make_tray_menu(i18n, ui_queue)
    return pystray.Icon("llmspeed_tray", make_icon("–", ICON_COLORS["idle"]),
                        APP_NAME, menu)


def make_tray_menu(i18n, ui_queue):
    """Меню трея; пересобирается при смене языка."""
    import pystray

    def on_settings(_icon, _item):
        ui_queue.put(("settings", None))

    def on_quit(_icon, _item):
        ui_queue.put(("quit", None))

    return pystray.Menu(
        pystray.MenuItem(i18n.t("menu_settings"), on_settings, default=True),
        pystray.MenuItem(i18n.t("menu_quit"), on_quit),
    )


def retitle_tray_menu(icon, i18n, ui_queue):
    """Перестроить меню трея после смены языка."""
    try:
        icon.menu = make_tray_menu(i18n, ui_queue)
        icon.update_menu()
    except Exception as exc:
        log("retitle_tray_menu failed: %r" % (exc,))


# -------------------------------------------------------- окно настроек -----
def _app_icon_image():
    """Иконка программы (синяя молния) для окна настроек и панели задач."""
    candidates = [os.path.join(APP_DIR, "app.ico")]
    meipass = getattr(sys, "_MEIPASS", None)   # распакованные ресурсы onefile-exe
    if meipass:
        candidates.append(os.path.join(meipass, "app.ico"))
    for path in candidates:
        try:
            if os.path.exists(path):
                return tk_image_from_ico(path)
        except Exception as exc:
            log("app icon load failed for %s: %r" % (path, exc))
    return None


def tk_image_from_ico(path):
    from PIL import Image, ImageTk
    img = Image.open(path)
    try:
        img.size = (64, 64)
    except Exception:
        img = img.resize((64, 64))
    img = img.convert("RGBA")
    return ImageTk.PhotoImage(img)


def apply_window_icon(win):
    """Ставит иконку окна - она же появится на кнопке в панели задач."""
    try:
        photo = getattr(apply_window_icon, "_cache", None)
        if photo is None:
            photo = _app_icon_image()
            apply_window_icon._cache = photo
        if photo is not None:
            win.iconphoto(True, photo)
    except Exception as exc:
        log("window icon failed: %r" % (exc,))


class Tooltip:
    """Всплывающая подсказка для любого ttk/tk-виджета (у ttk её нет из коробки)."""

    def __init__(self, widget, text, delay=350, waplength=420):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.waplength = waplength
        self._after_id = None
        self._win = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _event=None):
        self._cancel()
        self._after_id = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self._after_id is not None:
            try:
                self.widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _show(self):
        if self._win is not None:
            return
        try:
            x = self.widget.winfo_rootx() + 8
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        except Exception:
            return
        import tkinter as tk
        win = tk.Toplevel(self.widget.winfo_toplevel())
        win.wm_overrideredirect(True)
        win.attributes("-topmost", True)
        tk.Label(win, text=self.text, justify="left", background="#e6e6e6",
                 foreground="#1a1a1a", relief="solid", borderwidth=1,
                 wraplength=self.waplength, padx=8, pady=5).pack()
        win.update_idletasks()
        # не вылезать за правый/нижний край экрана
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        if x + win.winfo_width() > sw - 4:
            x = sw - win.winfo_width() - 4
        if y + win.winfo_height() > sh - 4:
            y = self.widget.winfo_rooty() - win.winfo_height() - 6
        win.wm_geometry("+%d+%d" % (max(0, x), max(0, y)))
        self._win = win

    def _hide(self, _event=None):
        self._cancel()
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None


def open_settings(root, cfg, st, on_saved, i18n):
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    win = tk.Toplevel(root)
    win.title(i18n.t("app_settings_title", APP_NAME, APP_VERSION))
    win.resizable(False, False)
    win.attributes("-topmost", False)
    apply_window_icon(win)

    frm = ttk.Frame(win, padding=14)
    frm.grid(row=0, column=0, sticky="nsew")

    ttk.Label(frm, text=i18n.t("label_server_url")).grid(row=0, column=0, sticky="w")
    v_url = tk.StringVar(value=cfg["server_url"])
    e_url = ttk.Entry(frm, textvariable=v_url, width=44)
    e_url.grid(row=1, column=0, columnspan=2, sticky="we", pady=(3, 10))

    ttk.Label(frm, text=i18n.t("label_log_dir")).grid(row=2, column=0, sticky="w")
    v_dir = tk.StringVar(value=cfg["log_dir"])
    e_dir = ttk.Entry(frm, textvariable=v_dir, width=44)
    e_dir.grid(row=3, column=0, sticky="we", pady=(3, 2))
    btn_browse = ttk.Button(frm, text=i18n.t("button_browse"),
                            command=lambda: v_dir.set(
                                filedialog.askdirectory(initialdir=v_dir.get() or "/")
                                or v_dir.get()))
    btn_browse.grid(row=3, column=1, padx=(6, 0))

    ttk.Label(frm, text=i18n.t("hint_log_dir_example"), foreground="#777777").grid(
        row=4, column=0, columnspan=2, sticky="w", pady=(0, 10))

    v_api = tk.BooleanVar(value=bool(cfg["api_check"]))
    chk = ttk.Checkbutton(frm, text=i18n.t("check_api"), variable=v_api)
    chk.grid(row=5, column=0, columnspan=2, sticky="w")
    Tooltip(chk, i18n.t("tip_api"))

    status = tk.StringVar(value="")
    lbl_status = ttk.Label(frm, textvariable=status, foreground="#2b6cb0", wraplength=380)
    lbl_status.grid(row=6, column=0, columnspan=2, sticky="w", pady=(8, 8))

    AUTO_SAVE_MS = 700
    pending = {"id": None}

    def normalize_url(raw):
        url = raw.strip()
        if url and not re.match(r"^https?://", url):
            url = "http://" + url
        return url

    def apply_settings(final=False):
        """Автосохранение. final=True — при закрытии окна: дописать http://."""
        pending["id"] = None
        raw = v_url.get().strip()
        url = normalize_url(raw)
        if final and url != raw:
            v_url.set(url)
        if not url:
            status.set(i18n.t("status_empty_url"))
            return
        d = v_dir.get().strip()
        cur = cfg.save({"server_url": url, "log_dir": d, "api_check": bool(v_api.get())})
        on_saved(cur)
        log("settings autosaved: %r" % (cur,))
        saved_text = i18n.t("status_saved")
        if d and not os.path.isdir(d):
            status.set(i18n.t("status_saved_missing_dir"))
        else:
            status.set(saved_text)
        win.after(1500, lambda: status.set("") if status.get() == saved_text else None)

    def schedule_save(*_a):
        if pending["id"] is not None:
            try:
                win.after_cancel(pending["id"])
            except Exception:
                pass
        pending["id"] = win.after(AUTO_SAVE_MS, apply_settings)

    v_url.trace_add("write", schedule_save)
    v_dir.trace_add("write", schedule_save)
    v_api.trace_add("write", schedule_save)

    for entry in (e_url, e_dir):
        entry.bind("<FocusOut>", lambda _e: apply_settings(), add="+")
        entry.bind("<Return>", lambda _e: apply_settings(), add="+")

    def on_close():
        if pending["id"] is not None:
            try:
                win.after_cancel(pending["id"])
            except Exception:
                pass
        apply_settings(final=True)
        win.destroy()

    win.protocol("WM_DELETE_WINDOW", on_close)

    def check():
        url = normalize_url(v_url.get())
        status.set(i18n.t("status_checking", url))
        win.update_idletasks()

        def work():
            ok, model = ApiProbe.probe(url)
            win.after(0, lambda: status.set(
                i18n.t("status_server_ok", model) if ok else i18n.t("status_server_fail")))
        threading.Thread(target=work, daemon=True).start()

    # ---- нижний ряд: переключатель языка слева, кнопки справа ----
    btns = ttk.Frame(frm)
    btns.grid(row=8, column=0, columnspan=2, sticky="we", pady=(6, 0))

    def choose_language(code):
        i18n.set_language(code)
        cfg.save({"language": code})
        log("language -> %s" % code)
        on_saved({"language": code})
        try:
            x0, y0 = win.winfo_rootx(), win.winfo_rooty()
        except Exception:
            x0, y0 = 0, 0
        win.destroy()
        # перерисовать окно на новом языке, на том же месте
        new_win = open_settings(root, cfg, st, on_saved, i18n)
        try:
            new_win.geometry("+%d+%d" % (x0, y0))
        except Exception:
            pass

    names = i18n.available or {"en": "English"}
    current = names.get(i18n.lang, i18n.lang)

    lang_holder = {"menu": None, "btn": None}

    def popup_languages():
        menu = tk.Menu(win, tearoff=0)
        lang_holder["menu"] = menu
        for code, name in names.items():
            menu.add_radiobutton(
                label=name, value=code,
                variable=tk.StringVar(value=i18n.lang),
                command=lambda c=code: choose_language(c))
        btn = lang_holder["btn"]
        menu.tk_popup(btn.winfo_rootx(),
                      btn.winfo_rooty() - (menu.winfo_reqheight() + 4))

    btn_lang = ttk.Button(btns, text="🌐  " + current, width=14,
                          command=popup_languages)
    btn_lang.pack(side="left")
    lang_holder["btn"] = btn_lang
    Tooltip(btn_lang, i18n.t("tooltip_language"))

    ttk.Button(btns, text=i18n.t("button_close"), command=on_close).pack(side="right")
    btn_check = ttk.Button(btns, text=i18n.t("button_check_server"), command=check)
    btn_check.pack(side="right", padx=(0, 6))
    Tooltip(btn_check, i18n.t("tip_check_server"))

    ttk.Label(frm, text="%s   ·   %s" % (i18n.t("author"), APP_EMAIL),
              foreground="#999999").grid(
        row=9, column=0, columnspan=2, sticky="e", pady=(12, 0))

    win.update_idletasks()
    win.geometry("+%d+%d" % (
        max(0, (win.winfo_screenwidth() - win.winfo_width()) // 2),
        max(0, (win.winfo_screenheight() - win.winfo_height()) // 3)))
    win.lift()
    win.focus_force()
    e_url.focus_set()
    return win


# ------------------------------------------------------------------- main ---
def single_instance():
    try:
        ctypes.windll.kernel32.CreateMutexW(None, False, MUTEX_NAME)
        return ctypes.windll.kernel32.GetLastError() != 183  # ERROR_ALREADY_EXISTS
    except Exception:
        return True


def set_app_user_model_id():
    """Свой идентификатор приложения: панель задач группирует окно под нашим
    именем и берёт иконку из exe/app.ico, а не иконку pythonw.exe."""
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            ctypes.c_wchar_p("Kleymenov.LlmSpeedTray"))
    except Exception as exc:
        log("AppUserModelID failed: %r" % (exc,))


def main():
    if "--test" in sys.argv:
        return run_test()

    set_app_user_model_id()

    cfg = ConfigStore()
    st = State()
    i18n = I18n(cfg["language"])

    watcher = LogWatcher(cfg, st)
    watcher.start()
    probe = ApiProbe(cfg, st)
    probe.start()

    import tkinter as tk
    import tkinter.messagebox as mb
    if not single_instance():
        root = tk.Tk()
        root.withdraw()
        mb.showinfo(APP_NAME, i18n.t("already_running"))
        return 0

    root = tk.Tk()
    root.withdraw()
    root.title(APP_NAME)

    try:                                   # pid-файл: run.cmd закрывает ровно нас
        with open(PID_PATH, "w", encoding="utf-8") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass

    watcher.tick()  # сразу встаём на конец активного лога, без «мигания» серым
    ui_queue = queue.Queue()
    icon = build_tray(cfg, st, ui_queue, i18n)
    tray_thread = threading.Thread(target=icon.run, daemon=True)
    tray_thread.start()

    cache = {"key": None, "win": None}

    def on_saved(saved):
        cache["key"] = None  # перерисовать иконку
        if isinstance(saved, dict) and "language" in saved:
            retitle_tray_menu(icon, i18n, ui_queue)

    def refresh():
        snap = st.snapshot()
        text, phase, tip = state_to_tray(snap, float(cfg["idle_timeout"]), i18n)
        key = (text, phase, i18n.lang)
        if key != cache["key"]:
            cache["key"] = key
            log("icon -> %r (%s) %s" % (text, phase, tip.replace("\n", " ")))
            try:
                icon.icon = make_icon(text, ICON_COLORS[phase])
            except Exception as exc:
                log("icon update failed: %r" % (exc,))
        model = snap["model"] or "—"
        srv = {None: i18n.t("server_state_not_checked"),
               True: i18n.t("server_state_online"),
               False: i18n.t("server_state_no_answer")}[snap["server_ok"]]
        title = i18n.t("tray_tooltip", tip, model, srv)
        if len(title) > 120:          # Windows обрезает подсказку трея по 128 символам
            title = title[:117] + "…"
        icon.title = title
        root.after(300, refresh)

    def poll():
        try:
            while True:
                action, _payload = ui_queue.get_nowait()
                if action == "settings":
                    if cache["win"] is not None and cache["win"].winfo_exists():
                        cache["win"].lift()
                        cache["win"].focus_force()
                    else:
                        cache["win"] = open_settings(root, cfg, st, on_saved, i18n)
                elif action == "quit":
                    log("quit requested")
                    watcher.stop()
                    probe.stop()
                    try:
                        icon.stop()
                    except Exception:
                        pass
                    root.quit()
                    return
        except queue.Empty:
            pass
        root.after(120, poll)

    refresh()
    poll()
    log("started, app_dir=%s" % APP_DIR)
    try:
        root.mainloop()
    finally:
        watcher.stop()
        probe.stop()
        try:
            icon.stop()
        except Exception:
            pass
        try:
            os.remove(PID_PATH)
        except Exception:
            pass
    return 0


def run_test(seconds=12):
    """Безоконная проверка парсера: печатает состояние раз в секунду."""
    cfg = ConfigStore()
    st = State()
    i18n = I18n(cfg["language"])
    w = LogWatcher(cfg, st)
    w.start()
    t0 = time.time()
    while time.time() - t0 < seconds:
        s = st.snapshot()
        text, phase, tip = state_to_tray(s, float(cfg["idle_timeout"]), i18n)
        print("%-6s icon=%-3s %s | log=%s" % (phase, text, tip.replace("\n", " "),
                                              os.path.basename(s["log_path"] or "-")))
        time.sleep(1.0)
    w.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
