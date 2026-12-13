# Icona nella barra delle applicazioni

[English](Tray-Icon) · [Русский](Tray-Icon-ru)

L'icona cambia a seconda di cosa sta facendo il modello.

| Icona | Stato | Significato |
|---|---|---|
| cerchio verde con un numero | **generazione** | numero = velocità attuale, token/s |
| `pp` arancione | **elaborazione del prompt** | il modello legge la richiesta, nessuna risposta ancora |
| `–` grigio | **inattivo** | nessuna generazione in corso |
| `–` rosso | **log non trovato** | controlla la cartella dei log nelle impostazioni |

## Il numero sull'icona

Mostra la **velocità istantanea** — degli ultimi ~3 secondi. È viva: salta insieme
alla generazione, così si vede il modello "respirare".

Se il numero cambia, il modello sta lavorando. Se si è bloccato e dopo qualche
secondo l'icona è diventata grigia, la risposta è finita.

## Tooltip

Passa il mouse sull'icona per i dettagli:

```
tg_3s (istantanea): 33.5 t/s
tg (media): 34.7 t/s
Modello: qwen/qwen3.8-27b
Server: non verificato
```

| Riga | Significato |
|---|---|
| `tg_3s` | velocità degli ultimi ~3 secondi — lo stesso numero dell'icona |
| `tg` | velocità media dell'intera risposta in corso |
| `Modello` | nome del modello caricato |
| `Server` | "online", "nessuna risposta" o "non verificato" |

### Differenza tra tg e tg_3s

- **`tg_3s`** — istantanea: 47, 42, 38, 51… salta, ma mostra onestamente cosa
  succede in questo momento. È quella disegnata sull'icona.
- **`tg`** — cumulativa: sale lentamente man mano che la risposta procede e
  attenua i picchi.

Se il modello rallenta su una risposta lunga, `tg` resta alta a lungo perché è
distribuita su tutta la risposta. `tg_3s` mostra subito il calo.

## Perché il numero non c'è sempre

Quando non c'è generazione non c'è nulla da mostrare — l'icona passa a "inattivo".
È normale: il programma non finge che stia succedendo qualcosa.

---

[← Installazione](Installation-it) · [Home](Home-it) · [Impostazioni →](Settings-it)
