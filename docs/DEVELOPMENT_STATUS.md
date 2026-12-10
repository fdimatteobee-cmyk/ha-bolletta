# Stato dello sviluppo

La repository migra una configurazione Home Assistant esistente verso un'integrazione dedicata.

## Implementato nel branch di sviluppo

- Manifest Home Assistant, metadati HACS e config flow luce/gas.
- Sensori nativi per le voci di costo e consumo, con binding predefiniti ai sensori di calcolo correnti.
- Periodo corrente esposto come sensore testuale.
- Procedura guidata per configurare ogni input numerico come entità, valore fisso o formula sicura.
- Reload dell'integrazione dopo la modifica delle opzioni.
- Snapshot automatici a fine bimestre e servizi `bolletta.create_snapshot` / `bolletta.get_history`; lo storico restituisce anche il record selezionato, i periodi disponibili e la serie cronologica per il grafico.
- Archivio SQLite interno con upsert per fornitura e periodo.
- Importatore non distruttivo e atomico per `bollette.db` e `bollette_gas.db`: legge le tabelle legacy senza scrivere sui database sorgenti.
- Traduzioni italiane, documentazione e workflow CI su Python 3.12/3.13.
- 17 test unitari (formula, input, periodi, storage, importazione e vista storico) superati nella CI Python 3.12/3.13.
- Card elettricità originale conservata senza redesign; audit delle sue 14 entità e delle dipendenze di navigazione in `docs/FRONTEND_PORTING.md`.

## Limiti ancora aperti

- L'importatore legacy è stato testato con fixture sintetiche, non ancora con copie reali dei database dell'utente.
- Le formule tariffarie di calcolo non sono definite nel configuration.yaml disponibile: sono richiamati sensori di calcolo esterni. Non vengono inventate.
- Le card Lovelace e i relativi editor visuali non sono ancora implementati; il contratto dati storico è stato preparato ma manca il wrapper frontend.
- La card gas e le quattro automazioni sono state condivise direttamente nella conversazione; i sorgenti devono ancora essere archiviati nel repository prima del porting fedele.
- Mancano test end-to-end con Home Assistant avviato e verifica grafica pixel-level.

## Migrazione e sicurezza dei dati

Il nuovo archivio è `/config/bollette/history.db`. I database esistenti `/config/bollette/bollette.db` e `/config/bollette/bollette_gas.db` vengono aperti in sola lettura durante l'importazione. L'importazione dei record avviene in una singola transazione per ciascuna fornitura: un errore non lascia uno storico importato a metà. I database legacy non vengono cancellati né modificati.

## Stato release

**Non installare ancora in produzione e non pubblicare una release HACS.** Il branch è un backend in sviluppo, non una release completa.
