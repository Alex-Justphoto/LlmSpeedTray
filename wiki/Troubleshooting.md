# Troubleshooting

[Русский](Troubleshooting-ru) · [Italiano](Troubleshooting-it)

## The icon shows "–", no number

Two possibilities:

- **Grey icon** — the model is not generating anything right now. That's normal.
  Start a reply in LM Studio and the numbers appear.
- **Red icon** — the log folder was not found. Right-click → Settings → check the
  "LM Studio server log folder" field. It should point to
  `.lmstudio\apps\bionic\server-logs` inside your profile.

## The number froze and doesn't change

Generation finished. A few seconds after the last token the icon switches to
"idle". Start a new reply and the numbers come back.

If a reply is running but the number is stuck, check that LM Studio really uses
the log folder you configured. Open the newest `.log` file in that folder and see
whether it grows during generation.

## It shows "Model: —"

There has not been a single model reply since the program started, so the name
has not appeared in the log yet. As soon as LM Studio generates something, the
name shows up.

Alternatively, enable "Poll the server via API" — then the name comes straight
from the server without waiting for generation.

## It shows the wrong model

The name is taken from the log at the moment a model starts or finishes a reply.
If you switched models in LM Studio but have not generated anything yet, the
program may still show the previous one. After the first reply from the new model
the name updates.

## "The program is already running"

The icon is already in the tray. Look in the notification area — it may be hidden
under the `^` arrow. A second instance deliberately does not start so the tray
never holds two icons.

## Windows won't let me run the installer

"Windows protected your PC" appears — that's SmartScreen, the file is not
code-signed. Click **More info** → **Run anyway**.

## My antivirus flags the exe

The program is built with PyInstaller, and that packer occasionally triggers
false positives. The source is open — you can build it yourself from the sources
(see `build.cmd` in the repository).

## Does it affect generation speed

No. The program only reads the log file, and from where it left off rather than
re-reading the whole thing. It uses no VRAM and does not load the model.

API requests (when the checkbox is on) read the model list; they also use no VRAM
and start no generation.

## Does it work when LM Studio isn't running?

Yes, it starts — but the icon will be red: there is no log to read. As soon as
LM Studio starts and begins writing the log, the icon comes alive on its own.

---

[← Languages](Languages) · [Home](Home)
