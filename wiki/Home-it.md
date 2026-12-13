# LlmSpeedTray

[English](Home) · [Русский](Home-ru)

**Velocità di generazione dei token di LM Studio — direttamente nella barra delle applicazioni di Windows.**

[![Versione](https://img.shields.io/badge/versione-1.0-blue)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-0078D6)](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest)
[![Lingue](https://img.shields.io/badge/EN%20%C2%B7%20RU%20%C2%B7%20IT-lightgrey)](Languages-it)

Il programma mostra la velocità di generazione dei token come numero direttamente
sull'icona nella barra delle applicazioni. Non serve tenere aperta la finestra di
LM Studio, passare da una scheda all'altra o leggere i log — la velocità è sempre
visibile, sopra qualsiasi finestra.

![Stati dell'icona](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/download/v1.0/tray-states-it.png)

## Avvio rapido

1. Scarica **[LlmSpeedTray-Setup.exe](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest/download/LlmSpeedTray-Setup.exe)**
2. Avvialo — accanto comparirà la cartella `LlmSpeedTray` con il programma
3. Avvia `LlmSpeedTray.exe` da quella cartella
4. Se LM Studio sta generando, l'icona mostra subito la velocità

Non c'è nulla da installare, Python non è necessario.

## Documentazione

| Pagina | Contenuto |
|---|---|
| **[Installazione](Installation-it)** | installazione, avvio automatico, primo avvio |
| **[Icona nella barra](Tray-Icon-it)** | cosa significano icona e numero |
| **[Impostazioni](Settings-it)** | indirizzo del server, cartella dei log, casella API |
| **[Lingue](Languages-it)** | cambio della lingua dell'interfaccia |
| **[Problemi](Troubleshooting-it)** | niente numero, bloccato, modello sbagliato |

## Cosa mostra

- **velocità istantanea** — come numero sull'icona
- **velocità media della risposta** — nel tooltip al passaggio del mouse
- **il nome del modello caricato**
- **cosa sta succedendo:** generazione, elaborazione del prompt o inattività

## Perché non dà fastidio

- legge il log di LM Studio invece di martellare il server
- non invia prompt e non avvia generazioni
- non occupa VRAM
- funziona insieme a qualsiasi altro programma

## Requisiti

- Windows 10 o 11
- LM Studio con il server locale attivo (predefinito `http://127.0.0.1:1234`)

---

**Autore:** Alexey Kleymenov, Kazan, RU · [alexsheady@gmail.com](mailto:alexsheady@gmail.com)
