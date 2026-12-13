"""Проставляет описание и домашнюю страницу репозитория."""
import json
import subprocess
import urllib.request

OWNER, REPO = "Alex-Justphoto", "LlmSpeedTray"

PAYLOAD = {
    "description": "Shows LM Studio token generation speed (tg/tg_3s) as a number "
                   "on a Windows system tray icon. Reads the server log - no API calls, "
                   "no prompts sent to the model.",
    "homepage": "https://github.com/Alex-Justphoto/LlmSpeedTray/wiki",
}


def token():
    out = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True, text=True, encoding="utf-8").stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет токена")


req = urllib.request.Request(
    "https://api.github.com/repos/%s/%s" % (OWNER, REPO),
    data=json.dumps(PAYLOAD).encode(), method="PATCH")
req.add_header("Authorization", "token " + token())
req.add_header("Accept", "application/vnd.github+json")
req.add_header("Content-Type", "application/json")
with urllib.request.urlopen(req, timeout=60) as r:
    d = json.loads(r.read())
print("описание:", d.get("description"))
print("homepage:", d.get("homepage"))
