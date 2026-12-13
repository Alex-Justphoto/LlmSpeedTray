# Tray icon

[Русский](Tray-Icon-ru) · [Italiano](Tray-Icon-it)

The icon changes depending on what the model is doing.

| Icon | State | Meaning |
|---|---|---|
| green circle with a number | **generating** | number = current speed, tokens/s |
| orange `pp` | **prompt processing** | the model is reading your prompt, no reply yet |
| grey `–` | **idle** | nothing is generating |
| red `–` | **log not found** | check the log folder in Settings |

## The number on the icon

It shows the **instant speed** — over the last ~3 seconds. It's alive: it jumps
along with generation, so you can see the model "breathing".

If the number changes, the model is working. If it froze and the icon turned grey
a few seconds later, the reply finished.

## Tooltip

Hover over the icon for details:

```
tg_3s (instant): 33.5 t/s
tg (average): 34.7 t/s
Model: qwen/qwen3.8-27b
Server: not polled
```

| Line | Meaning |
|---|---|
| `tg_3s` | speed over the last ~3 seconds — the same number as on the icon |
| `tg` | average speed over the whole current reply |
| `Model` | the loaded model name |
| `Server` | "online", "no response" or "not polled" |

### tg vs tg_3s

- **`tg_3s`** — instant: 47, 42, 38, 51… it jumps, but it honestly shows what is
  happening right now. That's what we draw on the icon.
- **`tg`** — cumulative: it creeps up smoothly as the reply progresses and
  smooths out the spikes.

If the model slows down on a long reply, `tg` stays high for a long time because
it is spread over the whole reply. `tg_3s` shows the dip immediately.

## Why the number isn't always there

When nothing is generating there is nothing to show — the icon switches to
"idle". That's normal: the program doesn't pretend something is happening.

---

[← Installation](Installation) · [Home](Home) · [Settings →](Settings)
