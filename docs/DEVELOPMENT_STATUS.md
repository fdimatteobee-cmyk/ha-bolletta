# Stato dello sviluppo

La repository migra una configurazione Home Assistant esistente verso un'integrazione dedicata.

## Implementato nel branch di sviluppo

- Manifest Home Assistant, metadati HACS e config flow luce/gas.
- Sensori nativi per le voci di costo e consumo, con binding predefiniti ai sensori di calcolo correnti; per il gas sono esposte separatamente quota fissa commercializzazione e quota fissa rete/oneri.
- Procedura guidata per configurare ogni input numerico come entità, valore fisso o formula sicura.
- Reload dell'integrazione dopo la modifica delle opzioni.
- Snapshot automatici a fine bimestre e servizi `bolletta.create_snapshot` / `bolletta.get_history`.
- Archivio SQLite interno con upsert per fornitura e periodo.
- Importatore non distruttivo e atomico per `bollette.db` e `bollette_gas.db`; i record importati sono normalizzati al contratto metriche comune quando esposti dal servizio storico.
- Il servizio storico restituisce record selezionato, periodi disponibili, valori live separati per il bimestre corrente e serie cronologica.
- Wrapper Lovelace iniziale per elettricità: riutilizza il sorgente originale `custom:button-card`, espone stati legacy sintetici, collega navigazione e storico.
- Editor visuale della card elettrica per scegliere il periodo iniziale.
- Registrazione delle risorse statiche frontend e modulo JS generato dalla sorgente YAML originale, incluso nel branch.
- Sorgenti originali di entrambe le card e quattro automazioni conservati in `legacy/`.
- 29 test unitari Python e test Node per navigazione, selezione periodo e dati della card elettrica.
- CI superata su Python 3.12/3.13, con controlli sintassi JavaScript e compilazione Python.

## Limiti ancora aperti

- Il wrapper elettrico non è ancora verificato in un'istanza Home Assistant reale; manca il confronto screenshot con la card originale.
- La card gas e il relativo editor visuale non sono implementati.
- Le quattro automazioni legacy sono archiviate come riferimento; la nuova integrazione ne sostituisce le funzioni principali, quindi non vanno attivate insieme senza una migrazione controllata.
- Le formule tariffarie di calcolo non sono definite nel configuration.yaml disponibile: sono richiamati sensori di calcolo esterni. Non vengono inventate.
- L'importatore legacy è stato testato con fixture sintetiche, non ancora con copie reali dei database dell'utente.
- Mancano test end-to-end con Home Assistant avviato, test config-flow completi e validazione del percorso di rollback.

## Migrazione e sicurezza dei dati

Il nuovo archivio è `/config/bollette/history.db`. I database esistenti `/config/bollette/bollette.db` e `/config/bollette/bollette_gas.db` vengono aperti in sola lettura durante l'importazione. L'importazione dei record avviene in una singola transazione per ciascuna fornitura: un errore non lascia uno storico importato a metà. I database legacy non vengono cancellati né modificati. Se un database legacy è corrotto o contiene metadati incompatibili, l'importazione viene interrotta atomicamente e l'integrazione continua ad avviarsi: il file originale resta intatto e l'errore viene registrato nel log.

## Stato release

**Non installare ancora in produzione e non pubblicare una release HACS.** Il branch contiene il backend prototipale e il primo wrapper elettrico, ma non ha ancora superato la verifica end-to-end e grafica in Home Assistant.

La validazione degli input numerici rifiuta `NaN`, infinito e valori fuori scala per formule, valori fissi ed entità: questi valori non possono propagarsi nei sensori o nell'archivio storico.
