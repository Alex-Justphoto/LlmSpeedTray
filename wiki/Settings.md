# Settings

[Русский](Settings-ru) · [Italiano](Settings-it)

Right-click the icon → **Settings**. A left click on the icon opens the same
window straight away.

## Fields

### LM Studio server address

For example `http://127.0.0.1:1234`.

It is only used by the "Check server" button and the "Poll the server via API"
checkbox. It does not affect the displayed speed: the speed comes from the log,
not from the server.

### LM Studio server log folder

Where the program reads the speed from. Default:

```
C:\Users\<your-name>\.lmstudio\apps\bionic\server-logs
```

The path is filled in automatically for the current Windows user. Change it only
if LM Studio keeps logs elsewhere — for example, if you moved it to another disk.

If `config.json` holds a path from another machine (e.g. `C:\Users\Ivan\...`),
the program replaces the user name with the actual one on startup.

Next to the field is a **Browse…** button to pick the folder in Explorer.

### Poll the server via API

Off by default.

| State | What happens |
|---|---|
| off | no requests to the server at all (except pressing "Check server") |
| on | one `GET /api/v0/models` every 5 seconds — a model-list request, read-only |

Why turn it on: the tray tooltip shows the server status ("online" / "no
response") and the model name comes straight from the server instead of the log.

What does **not** happen: no prompts are sent to the model, no generation is
started, no VRAM is used.

### Globe button

Switches the interface language. See [Languages](Languages).

## Buttons

| Button | What it does |
|---|---|
| **Check server** | one `GET /api/v0/models` request to the address above. Shows whether the server responds and which model is loaded |
| **Close** | saves changes and closes the window |

## Auto-save

There is no "Save" button — settings save themselves:

- 0.7 seconds after editing a field
- when leaving the field (Tab or a click elsewhere)
- on Enter
- when the window closes

"Saved" appears at the bottom for a second. If the log folder does not exist,
you get a warning: "Saved. Warning: the log folder does not exist".

## Where settings live

In `config.json` next to the program:

```json
{
  "server_url": "http://127.0.0.1:1234",
  "log_dir": "C:\\Users\\Alex\\.lmstudio\\apps\\bionic\\server-logs",
  "api_check": false,
  "language": "en"
}
```

You can edit it by hand — the program reads it on the next start.

---

[← Tray icon](Tray-Icon) · [Home](Home) · [Languages →](Languages)
