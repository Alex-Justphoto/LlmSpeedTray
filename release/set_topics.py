"""Проставляет topics (теги) репозитория через GitHub API.

Токен берётся из Git Credential Manager — в файлах не хранится.
"""
import json
import subprocess
import sys
import urllib.error
import urllib.request

OWNER, REPO = "Alex-Justphoto", "LlmSpeedTray"

TOPICS = [
    "lm-studio",
    "llama-cpp",
    "local-llm",
    "llm",
    "system-tray",
    "windows",
    "tokens-per-second",
    "inference",
    "python",
    "tkinter",
    "pystray",
    "monitoring",
]


def token():
    out = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True, text=True, encoding="utf-8").stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет токена от Git Credential Manager")


def api(url, payload, method="PUT"):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method=method)
    req.add_header("Authorization", "token " + token())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


url = "https://api.github.com/repos/%s/%s/topics" % (OWNER, REPO)
res = api(url, {"names": TOPICS})
print("topics установлены:")
for t in res.get("names", []):
    print("  ", t)
