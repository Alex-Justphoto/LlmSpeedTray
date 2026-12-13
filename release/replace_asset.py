"""Заменяет ассет в релизе: удаляет старый файл и загружает новый.

Использование: python replace_asset.py <локальный_файл> <имя_в_релизе>
"""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

OWNER, REPO, TAG = "Alex-Justphoto", "LlmSpeedTray", "v1.0"


def token():
    out = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True, text=True, encoding="utf-8").stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1].strip()
    raise SystemExit("нет токена")


def get_release(tok):
    url = "https://api.github.com/repos/%s/%s/releases/tags/%s" % (OWNER, REPO, TAG)
    req = urllib.request.Request(url)
    req.add_header("Authorization", "token " + tok)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def delete_asset(tok, asset_id):
    url = "https://api.github.com/repos/%s/%s/releases/assets/%d" % (OWNER, REPO, asset_id)
    req = urllib.request.Request(url, method="DELETE")
    req.add_header("Authorization", "token " + tok)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def upload(tok, rel, path, name):
    mime = "image/png" if name.lower().endswith(".png") else "application/octet-stream"
    up = rel["upload_url"].split("{")[0] + "?name=" + name
    data = open(path, "rb").read()
    req = urllib.request.Request(up, data=data, method="POST")
    req.add_header("Authorization", "token " + tok)
    req.add_header("Content-Type", mime)
    req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


if __name__ == "__main__":
    local = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else os.path.basename(local)

    tok = token()
    rel = get_release(tok)

    for a in rel.get("assets", []):
        if a["name"] == name:
            print("удаляю старый:", a["name"], "id", a["id"])
            print("  ответ:", delete_asset(tok, a["id"]))

    print("загружаю новый:", name)
    res = upload(tok, rel, local, name)
    print("  ok:", res["browser_download_url"], "| размер:", res["size"])
