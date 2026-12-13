# Impostazioni

[English](Settings) · [Русский](Settings-ru)

Clic destro sull'icona → **Impostazioni**. Un clic sinistro sull'icona apre
subito la stessa finestra.

## Campi

### Indirizzo del server LM Studio

Per esempio `http://127.0.0.1:1234`.

Serve **solo** al pulsante "Verifica server" e alla casella "Interroga il server
via API". Non influisce sulla velocità mostrata: la velocità viene dal log, non
dal server.

### Cartella dei log del server LM Studio

Da dove il programma legge la velocità. Predefinito:

```
C:\Users\<il-tuo-nome>\.lmstudio\apps\bionic\server-logs
```

Il percorso viene compilato automaticamente per l'utente Windows attuale.
Cambialo solo se LM Studio tiene i log altrove — per esempio se l'hai spostato su
un altro disco.

Se `config.json` contiene un percorso di un'altra macchina (es. `C:\Users\Ivan\...`),
il programma sostituisce il nome utente con quello attuale all'avvio.

Accanto al campo c'è il pulsante **Sfoglia…** per scegliere la cartella in Esplora file.

### Interroga il server via API

Disattivato per impostazione predefinita.

| Stato | Cosa succede |
|---|---|
| spento | nessuna richiesta al server (tranne premere "Verifica server") |
| acceso | una `GET /api/v0/models` ogni 5 secondi — richiesta dell'elenco modelli, sola lettura |

Perché attivarlo: il tooltip dell'icona mostra lo stato del server ("online" /
"nessuna risposta") e il nome del modello arriva direttamente dal server invece
che dal log.

Cosa **non** succede: al modello non vengono inviati prompt, nessuna generazione
parte, nessuna VRAM viene occupata.

### Pulsante con il globo

Cambia la lingua dell'interfaccia. Vedi [Lingue](Languages-it).

## Pulsanti

| Pulsante | Cosa fa |
|---|---|
| **Verifica server** | una richiesta `GET /api/v0/models` all'indirizzo sopra. Mostra se il server risponde e quale modello è caricato |
| **Chiudi** | salva le modifiche e chiude la finestra |

## Salvataggio automatico

Non c'è un pulsante "Salva" — le impostazioni si salvano da sole:

- 0,7 secondi dopo aver modificato un campo
- uscendo dal campo (Tab o clic altrove)
- premendo Invio
- alla chiusura della finestra

In basso compare "Salvato" per un secondo. Se la cartella dei log non esiste,
compare un avviso: "Salvato. Attenzione: la cartella dei log non esiste".

## Dove stanno le impostazioni

Nel file `config.json` accanto al programma:

```json
{
  "server_url": "http://127.0.0.1:1234",
  "log_dir": "C:\\Users\\Alex\\.lmstudio\\apps\\bionic\\server-logs",
  "api_check": false,
  "language": "it"
}
```

Puoi modificarlo a mano — il programma lo legge al prossimo avvio.

---

[← Icona nella barra](Tray-Icon-it) · [Home](Home-it) · [Lingue →](Languages-it)
