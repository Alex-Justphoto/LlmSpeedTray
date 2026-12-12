"""Склеивает stub и zip-архив в один самораспаковывающийся exe.

Формат: [SfxStub.exe][метка-8-байт][zip-данные]
Stub ищет метку с конца файла и распаковывает zip в подпапку LlmSpeedTray.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUB = os.path.join(HERE, "SfxStub.exe")
ZIP = os.path.join(HERE, "payload.zip")
OUT = os.path.join(HERE, "LlmSpeedTray-Setup.exe")
MARK = b"SFX_ARCHIVE_START"


def main():
    for path in (STUB, ZIP):
        if not os.path.exists(path):
            print("нет файла:", path)
            return 1

    with open(STUB, "rb") as f:
        stub = f.read()
    with open(ZIP, "rb") as f:
        payload = f.read()

    with open(OUT, "wb") as f:
        f.write(stub)
        f.write(MARK)
        f.write(payload)

    size = os.path.getsize(OUT)
    print("setup: %s (%.1f МБ)" % (OUT, size / 1024 / 1024))
    print("  stub: %d байт, архив: %d байт" % (len(stub), len(payload)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
