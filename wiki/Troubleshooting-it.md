# Problemi

[English](Troubleshooting) · [Русский](Troubleshooting-ru)

## L'icona mostra "–", nessun numero

Due possibilità:

- **Icona grigia** — il modello non sta generando nulla in questo momento. È
  normale. Avvia una risposta in LM Studio e i numeri compaiono.
- **Icona rossa** — la cartella dei log non è stata trovata. Clic destro →
  Impostazioni → controlla il campo "Cartella dei log del server LM Studio".
  Deve puntare a `.lmstudio\apps\bionic\server-logs` nel tuo profilo.

## Il numero si è bloccato e non cambia

La generazione è finita. Qualche secondo dopo l'ultimo token l'icona passa a
"inattivo". Avvia una nuova risposta e i numeri tornano.

Se una risposta è in corso ma il numero è fermo, verifica che LM Studio usi
davvero la cartella dei log impostata. Apri il file `.log` più recente in quella
cartella e guarda se cresce durante la generazione.

## Mostra "Modello: —"

Dall'avvio del programma non c'è stata nessuna risposta del modello, quindi il
nome non è ancora comparso nel log. Appena LM Studio genera qualcosa, il nome
appare.

In alternativa attiva "Interroga il server via API" — così il nome arriva
direttamente dal server senza aspettare una generazione.

## Mostra il modello sbagliato

Il nome viene preso dal log nel momento in cui un modello inizia o finisce una
risposta. Se hai cambiato modello in LM Studio ma non hai ancora generato nulla,
il programma può mostrare quello precedente. Dopo la prima risposta del nuovo
modello il nome si aggiorna.

## "Programma già in esecuzione"

L'icona è già nella barra delle applicazioni. Guarda nell'area di notifica —
potrebbe essere nascosta sotto la freccia `^`. Una seconda istanza non parte di
proposito, per non avere due icone nella barra.

## Windows non mi lascia avviare il programma di installazione

Compare "Windows ha protetto il PC" — è SmartScreen, il file non ha una firma
digitale. Clicca **Ulteriori informazioni** → **Esegui comunque**.

## L'antivirus segnala l'exe

Il programma è compilato con PyInstaller, e questo packer a volte genera falsi
positivi. Il codice sorgente è aperto — puoi compilarlo da solo dai sorgenti
(vedi `build.cmd` nel repository).

## Influisce sulla velocità di generazione?

No. Il programma legge solo il file di log, e da dove si era fermato invece di
rileggerlo tutto. Non usa VRAM e non carica il modello.

Le richieste API (con la casella attiva) leggono l'elenco dei modelli; anche loro
non usano VRAM e non avviano generazioni.

## Funziona se LM Studio non è avviato?

Sì, parte — ma l'icona sarà rossa: non c'è un log da leggere. Appena LM Studio
si avvia e inizia a scrivere il log, l'icona si riattiva da sola.

---

[← Lingue](Languages-it) · [Home](Home-it)
