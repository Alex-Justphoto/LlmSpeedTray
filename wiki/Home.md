# LlmSpeedTray

[Русский](Home-ru) · [Italiano](Home-it)

**LM Studio token generation speed — right in the Windows system tray.**

[![Version](https://img.shields.io/badge/version-1.0-blue)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Languages](https://img.shields.io/badge/EN%20%C2%B7%20RU%20%C2%B7%20IT-lightgrey)](Languages)

The program shows the current token generation speed as a number right on the
system tray icon. No need to keep the LM Studio window open, switch between tabs
or read logs — the speed is always visible, on top of any windows.

![Tray states](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/download/v1.0/tray-states-en.png)

## Quick start

1. Download **[LlmSpeedTray-Setup.exe](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest/download/LlmSpeedTray-Setup.exe)**
2. Run it — a `LlmSpeedTray` folder appears next to it with the program
3. Launch `LlmSpeedTray.exe` from that folder
4. If LM Studio is generating, the icon shows the speed immediately

Nothing to install, Python is not required.

## Documentation

| Page | About |
|---|---|
| **[Installation](Installation)** | setup, autostart, first run |
| **[Tray icon](Tray-Icon)** | what each icon and number means |
| **[Settings](Settings)** | server address, log folder, API checkbox |
| **[Languages](Languages)** | switching the interface language |
| **[Troubleshooting](Troubleshooting)** | no number, frozen, wrong model |

## What it shows

- **speed right now** — as a number on the icon
- **average speed for the reply** — in the hover tooltip
- **the loaded model name**
- **what is happening:** generating, processing the prompt, or idle

## Why it doesn't get in the way

- reads the LM Studio log instead of hammering the server
- sends no prompts and starts no generation
- occupies no VRAM
- runs alongside any other program

## Requirements

- Windows 10 or 11
- LM Studio with the local server enabled (default `http://127.0.0.1:1234`)

---

**Author:** Alexey Kleymenov, Kazan, RU · [alexsheady@gmail.com](mailto:alexsheady@gmail.com)
