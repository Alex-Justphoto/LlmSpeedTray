# LlmSpeedTray

[Русская версия](README.md)

[Download installer](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest) · [Documentation wiki](https://github.com/Alex-Justphoto/LlmSpeedTray/wiki) · [Illustrated guide](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest/download/LlmSpeedTray.html)

Shows LM Studio's token generation speed in the Windows system tray.

![LlmSpeedTray](docs/screenshot.png)

## How it works

The speed is taken **from the server log** that LM Studio writes itself — with no
API calls involved:

```
%USERPROFILE%\.lmstudio\apps\bionic\server-logs\<year-month>\<date>.N.log
```

The log contains lines like:

```
slot print_timing: id 1 | task 5490 | n_gen = 342, tg = 27.20 t/s, tg_3s = 26.00 t/s
```

`tg` is the average speed over the whole reply, `tg_3s` is the speed over the last
~3 seconds (the icon shows that one, as the most "live" value).

The server is not loaded by this: reading a file takes nothing away from
generation, so the program runs happily alongside Hermes and other environments.

**About network requests.** By default the program does not contact the server at
all — neither the model nor the API. The only exception: pressing "Check server"
or enabling the "Poll the server via API" checkbox sends `GET /api/v0/models` — a
model-list request, read-only. **Nothing is sent to the model**: no prompts, no
generation, no VRAM used.

## Tray icon

| Look | Meaning |
|---|---|
| green circle with a number | generating, the number is current tokens/s |
| orange "pp" | the model is processing the prompt (prompt processing) |
| grey "–" | idle |
| red "–" | log not found |

Hovering shows a tooltip: `tg_3s (instant)` — speed over the last ~3 s,
`tg (average)` — over the whole reply, plus the model name.

## Menu (right click on the icon)

- **Settings** — a window with the LM Studio server address and (if needed) the log folder.
- **Quit** — exit.

A left click on the icon also opens Settings (the first menu item is the default).

## Settings window

- **LM Studio server address** — e.g. `http://127.0.0.1:1234`. Used by the
  "Check server" button and the API checkbox; does not affect the speed.
- **Server log folder** — where the speed comes from. By default the path is built
  from the system home directory (`%USERPROFILE%`), so the current user's name is
  substituted, not someone else's. If `config.json` holds a path from another
  machine (e.g. `C:\Users\Ivan\...`), the program replaces the user name with the
  actual one on startup and rewrites the config. Non-standard paths
  (`D:\Custom\logs`) are left untouched.
- **Poll the server via API** — off by default. When enabled, the program sends one
  GET `/api/v0/models` every 5 seconds (read-only model list) so the tooltip can
  show the server status and the model name from the server. No prompts are sent
  to the model, no generation is started.

Changes are saved automatically — there is no "Save" button. Writing happens 0.7 s
after an edit, and also on leaving a field, on Enter, and when the window closes.
The window is non-modal and not always-on-top. Everything goes to `config.json`
next to the program.

## Languages

The interface is translated into English (default), Russian and Italian. All UI text
lives in separate files: `locales/en.json`, `locales/ru.json`, `locales/it.json` —
nothing is hardcoded in the source. The language is switched with the globe button in the bottom-left
corner of the settings window, which opens the list of available languages. The
choice is saved in `config.json` (`"language"`).

To add a new language: drop a `<code>.json` file into `locales/` (e.g. `de.json`)
with the same keys as `en.json` and a `_meta.language_name` field — the display
name for the list. No code changes needed; the file is picked up automatically.

## Author

Alexey Kleymenov, Kazan, RU — alexsheady@gmail.com

Version 1.0

## Files

- `llmspeed_tray.py` — source (the main file, edit here).
- `run.cmd` — runs the current version from source. Builds nothing, closes the
  previous instance itself via `running.pid`.
- `build.cmd` — rebuilds `LlmSpeedTray.exe` (only needed to hand the exe to
  another computer).
- `LlmSpeedTray.exe` — the built version (may lag behind the source).
- `app.ico` — the program icon.
- `config.json` — settings (including the selected language).
- `locales/` — UI translations: `en.json` (default), `ru.json`, `it.json`.
- `README.md` — Russian version of this document.
- `running.pid` — pid of the running instance (written by the program).
- `release/` — the self-extracting `LlmSpeedTray-Setup.exe` build.

## Release (to hand to others)

`release/LlmSpeedTray-Setup.exe` is a self-extracting archive (20 MB). On launch it
creates a `LlmSpeedTray` folder next to itself and puts the program and both README
files into it. The icon and the locales are not copied — they are already embedded
in `LlmSpeedTray.exe`. Nothing to install, Python not required. `/S` unpacks without
a dialog.

Rebuild the release after changes: `release\make_release.cmd`
(`LlmSpeedTray.exe` must be built first via `build.cmd`).

## Running

Double-click `run.cmd` — it always runs the current code from source.
For autostart, put a shortcut to `run.cmd` into `shell:startup`.
A second instance will not start (one tray icon only); `run.cmd` closes the
previous one itself.

Rebuilding the exe — `build.cmd` (or manually):

```
pyinstaller --noconfirm --onefile --noconsole --name LlmSpeedTray --icon app.ico ^
  --add-data "app.ico;." --add-data "locales;locales" --version-file version_info.txt llmspeed_tray.py
```

## License

MIT — see [LICENSE](LICENSE). Free to use, fork and modify.
