# Installation

[Русский](Installation-ru) · [Italiano](Installation-it)

## What you need

- Windows 10 or 11
- LM Studio with the local server running

Python and other software are not needed — everything is inside.

## Steps

### 1. Download the installer

Get **`LlmSpeedTray-Setup.exe`** from the
[latest release](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest).

### 2. Run it

The installer creates a `LlmSpeedTray` folder next to itself and unpacks the
program there:

```
LlmSpeedTray\
    LlmSpeedTray.exe
    README.md
    README.en.md
```

Nothing is written into the system — no services, no registry entries. To remove
the program, just delete that folder.

> **Windows SmartScreen.** The file is not code-signed, so the first launch may
> show "Windows protected your PC". Click **More info** → **Run anyway**.

### 3. Launch the program

Double-click `LlmSpeedTray.exe`. An icon appears in the tray — if LM Studio is
generating at that moment, the speed number shows immediately.

The first launch takes a few seconds while the program unpacks into a temporary
folder. Later launches are faster.

### 4. Check the log folder

Right-click the icon → **Settings**. The "LM Studio server log folder" field
should point to `.lmstudio\apps\bionic\server-logs` inside your profile:

```
C:\Users\<your-name>\.lmstudio\apps\bionic\server-logs
```

The path is usually correct already — the program fills it in for the current
Windows user automatically.

## Autostart

To start the program with Windows:

1. Press `Win+R`
2. Type `shell:startup` and press Enter
3. Copy a shortcut to `LlmSpeedTray.exe` into the folder that opens

That's it — the icon appears on its own at the next sign-in.

## Single instance

A second instance will not start: the program holds a mutex so the tray never
gets two icons. If the icon is already there, a second launch just shows
"The program is already running".

## Updating

1. Close the program (right-click the icon → Quit)
2. Download the new `LlmSpeedTray-Setup.exe`
3. Run it — files in the `LlmSpeedTray` folder are replaced

Your settings in `config.json` are kept.

## Uninstalling

Right-click the icon → Quit, then delete the `LlmSpeedTray` folder.
If you added it to autostart, remove the shortcut from `shell:startup`.

---

[← Home](Home) · [Tray icon →](Tray-Icon)
