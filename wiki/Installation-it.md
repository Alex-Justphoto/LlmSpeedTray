# Installazione

[English](Installation) · [Русский](Installation-ru)

## Cosa serve

- Windows 10 o 11
- LM Studio con il server locale attivo

Python e altri programmi non servono — è tutto già dentro.

## Passaggi

### 1. Scarica il programma di installazione

Prendi **`LlmSpeedTray-Setup.exe`** dalla pagina
[dell'ultima versione](https://github.com/Alex-Justphoto/LlmSpeedTray/releases/latest).

### 2. Avvialo

Il programma crea accanto a sé una cartella `LlmSpeedTray` e vi estrae il
programma:

```
LlmSpeedTray\
    LlmSpeedTray.exe
    README.md
    README.en.md
```

Non viene scritto nulla nel sistema — nessun servizio, nessuna voce di registro.
Per rimuovere il programma basta cancellare quella cartella.

> **Windows SmartScreen.** Il file non ha una firma digitale, quindi al primo
> avvio può comparire "Windows ha protetto il PC". Clicca **Ulteriori
> informazioni** → **Esegui comunque**.

### 3. Avvia il programma

Doppio clic su `LlmSpeedTray.exe`. Nella barra delle applicazioni compare
un'icona — se LM Studio sta generando in quel momento, il numero appare subito.

Il primo avvio richiede qualche secondo mentre il programma si estrae in una
cartella temporanea. Gli avvii successivi sono più rapidi.

### 4. Controlla la cartella dei log

Clic destro sull'icona → **Impostazioni**. Il campo "Cartella dei log del server
LM Studio" deve puntare a `.lmstudio\apps\bionic\server-logs` nel tuo profilo:

```
C:\Users\<il-tuo-nome>\.lmstudio\apps\bionic\server-logs
```

Di solito il percorso è già corretto — il programma lo imposta automaticamente
per l'utente Windows attuale.

## Avvio automatico

Per avviare il programma insieme a Windows:

1. Premi `Win+R`
2. Digita `shell:startup` e premi Invio
3. Copia nella cartella che si apre un collegamento a `LlmSpeedTray.exe`

Fatto — l'icona comparirà da sola al prossimo accesso.

## Istanza singola

Una seconda istanza non parte: il programma mantiene un mutex perché nella barra
non compaiano due icone. Se l'icona è già presente, un secondo avvio mostra solo
"Programma già in esecuzione".

## Aggiornamento

1. Chiudi il programma (clic destro sull'icona → Chiudi)
2. Scarica il nuovo `LlmSpeedTray-Setup.exe`
3. Avvialo — i file nella cartella `LlmSpeedTray` vengono sostituiti

Le tue impostazioni in `config.json` restano intatte.

## Disinstallazione

Clic destro sull'icona → Chiudi, poi cancella la cartella `LlmSpeedTray`.
Se l'hai aggiunto all'avvio automatico, rimuovi il collegamento da `shell:startup`.

---

[← Home](Home-it) · [Icona nella barra →](Tray-Icon-it)
