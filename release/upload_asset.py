"""Загружает один файл в существующий релиз GitHub."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

OWNER, REPO, TAG = "Alex-Justphoto", "LlmSpeedTray", "v1.0"


def token():
    out = subprocess.run(["git", "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True, encoding="utf-8").stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет токена")


def upload(path, name, mime="application/octet-stream"):
    tok = token()
    url = "https://api.github.com/repos/%s/%s/releases/tags/%s" % (OWNER, REPO, TAG)
    req = urllib.request.Request(url)
    req.add_header("Authorization", "token " + tok)
    with urllib.request.urlopen(req, timeout=60) as r:
        rel = json.loads(r.read())

    if any(a["name"] == name for a in rel["assets"]):
        print("уже загружен:", name)
        return

    up = rel["upload_url"].split("{")[0] + "?name=" + name
    data = open(path, "rb").read()
    req = urllib.request.Request(up, data=data, method="POST")
    req.add_header("Authorization", "token " + tok)
    req.add_header("Content-Type", mime)
    req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=300) as r:
        res = json.loads(r.read())
        print("ok:", res["browser_download_url"])


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        p = arg
        n = os.path.basename(p)
        mime = "image/png" if p.lower().endswith(".png") else "application/octet-stream"
        upload(p, n, mime)
