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
- Wrapper Lovelace per elettricità e gas: entrambi riutilizzano i sorgenti originali `custom:button-card`, espongono stati sintetici, collegano navigazione e storico.
- Editor visuale separato per ciascuna card per scegliere il periodo iniziale.
- Registrazione delle quattro risorse statiche frontend e moduli JS generati deterministicamente dai due YAML originali.
- Sorgenti originali di entrambe le card e quattro automazioni conservati in `legacy/`.
- 33 test unitari Python e test Node per navigazione, selezione periodo e dati delle due card. I test di migrazione coprono anche il mapping completo di tutte le metriche luce/gas dalle colonne legacy, import atomico, upsert dei periodi, rifiuto di schemi senza totale bolletta e immutabilità byte-per-byte del database sorgente.
- CI configurata su Python 3.12/3.13, con controlli di build, sintassi JavaScript, test frontend e compilazione Python.
- Validazione ufficiale Home Assistant `hassfest` superata; la validazione HACS è stata aggiunta ma richiede ancora metadati GitHub completi (descrizione, topic e licenza riconosciuta).

## Limiti ancora aperti

- Entrambi i wrapper non sono ancora verificati in un'istanza Home Assistant reale; mancano confronto screenshot e test end-to-end.
- Le quattro automazioni legacy sono archiviate come riferimento; la nuova integrazione ne sostituisce le funzioni principali, quindi non vanno attivate insieme senza una migrazione controllata.
- Le formule tariffarie di calcolo non sono definite nel configuration.yaml disponibile: sono richiamati sensori di calcolo esterni. Non vengono inventate.
- L'importatore legacy è stato testato con fixture sintetiche: import elettricità/gas, schema incompatibile o privo del totale bolletta segnalato esplicitamente, rollback atomico su periodo non valido, upsert ripetuto e confronto SHA-256 del file sorgente prima/dopo. Non è ancora stato verificato con copie reali dei database dell'utente.
- Mancano test end-to-end con Home Assistant avviato, test config-flow completi e validazione del percorso di rollback.

## Migrazione e sicurezza dei dati

Il nuovo archivio è `/config/bollette/history.db`. I database esistenti `/config/bollette/bollette.db` e `/config/bollette/bollette_gas.db` vengono aperti in sola lettura durante l'importazione. L'importazione dei record avviene in una singola transazione per ciascuna fornitura: un errore non lascia uno storico importato a metà. I database legacy non vengono cancellati né modificati. Se un database legacy è corrotto, non contiene le colonne obbligatorie (`period_key`, `period_label`, `totale_bolletta_stimata`) o contiene metadati incompatibili, l'importazione viene interrotta atomicamente e l'integrazione continua ad avviarsi: il file originale resta intatto e l'errore viene registrato nel log.

## Stato release

**Non installare ancora in produzione e non pubblicare una release HACS.** Il branch contiene il backend prototipale e i wrapper frontend iniziali, ma non ha ancora superato la verifica end-to-end e grafica in Home Assistant.

La validazione degli input numerici rifiuta `NaN`, infinito e valori fuori scala per formule, valori fissi ed entità: questi valori non possono propagarsi nei sensori o nell'archivio storico.
