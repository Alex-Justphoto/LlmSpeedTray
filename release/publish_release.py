"""Публикует GitHub Release с установщиком.

Токен берётся из Git Credential Manager (никаких секретов в файле).
Опционально прикладывается HTML-инструкция.
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

OWNER = "Alex-Justphoto"
REPO = "LlmSpeedTray"
TAG = "v1.0"
NAME = "LlmSpeedTray 1.0"
BASE = os.path.dirname(os.path.abspath(__file__))

NOTES = """Первая версия.

**Что делает**
- показывает скорость генерации токенов LM Studio цифрой на значке в трее
- значок меняется по фазам: генерация / обработка промпта / простой / лог не найден
- правый клик: Настройки / Закрыть

**Данные**
Скорость читается из серверного лога LM Studio. Запросы к модели не отправляются,
генерация не запускается, видеопамять не занимается.

**Установка**
Скачайте `LlmSpeedTray-Setup.exe` и запустите. Он создаст рядом папку
`LlmSpeedTray` с программой. Python не требуется.

**Языки**
English, Русский, Italiano — переключаются кнопкой с глобусом в настройках.

**Требования**
Windows 10/11, LM Studio с включённым локальным сервером.
"""


def token():
    out = subprocess.run(["git", "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True, encoding="utf-8").stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("не удалось получить токен от Git Credential Manager")


def api(url, data=None, method=None, raw=False):
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Authorization", "token " + TOKEN)
    req.add_header("Accept", "application/vnd.github+json")
    if data is not None and not raw:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            return json.loads(body) if not raw else body
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        print("HTTP %s: %s" % (e.code, body[:400]))
        raise


TOKEN = token()
print("токен получен")

# 1. создаём релиз (если уже есть — берём существующий)
payload = json.dumps({"tag_name": TAG, "name": NAME, "body": NOTES,
                      "draft": False, "prerelease": False}).encode()
try:
    rel = api("https://api.github.com/repos/%s/%s/releases" % (OWNER, REPO),
              data=payload, method="POST")
    print("релиз создан:", rel.get("html_url"))
except urllib.error.HTTPError as e:
    if e.code == 422:
        rel = api("https://api.github.com/repos/%s/%s/releases/tags/%s" % (OWNER, REPO, TAG))
        print("релиз уже существовал:", rel.get("html_url"))
    else:
        raise

upload_url = rel["upload_url"].split("{")[0]

# 2. прикладываем файлы
FILES = [
    ("LlmSpeedTray-Setup.exe", os.path.join(BASE, "LlmSpeedTray-Setup.exe"),
     "application/octet-stream"),
    ("LlmSpeedTray.html", os.path.join(os.path.dirname(BASE), "docs", "LlmSpeedTray.html"),
     "text/html"),
]

existing = {a["name"] for a in rel.get("assets", [])}
for asset_name, path, mime in FILES:
    if not os.path.exists(path):
        print("  пропуск (нет файла):", asset_name)
        continue
    if asset_name in existing:
        print("  уже загружен:", asset_name)
        continue
    data = open(path, "rb").read()
    print("  загружаю %s (%.1f МБ)…" % (asset_name, len(data) / 1024 / 1024))
    req = urllib.request.Request("%s?name=%s" % (upload_url, asset_name), data=data, method="POST")
    req.add_header("Authorization", "token " + TOKEN)
    req.add_header("Content-Type", mime)
    req.add_header("Accept", "application/vnd.github+json")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            res = json.loads(r.read())
            print("    ok:", res.get("browser_download_url"))
    except urllib.error.HTTPError as e:
        print("    ОШИБКА %s: %s" % (e.code, e.read().decode("utf-8", "replace")[:300]))

print("\nготово:", rel.get("html_url"))
