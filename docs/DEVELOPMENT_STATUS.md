# Stato dello sviluppo

La repository migra una configurazione Home Assistant esistente verso un'integrazione dedicata.

## Implementato nel branch di sviluppo

- Manifest Home Assistant, metadati HACS e config flow luce/gas.
- Sensori nativi per le voci di costo e consumo, con binding predefiniti ai sensori legacy "Vista" esistenti.
- Periodo selezionato esposto come sensore testuale.
- Override per input: entità, valore fisso o formula aritmetica sicura.
- Reload dell'integrazione dopo la modifica delle opzioni.
- Servizi `bolletta.create_snapshot` e `bolletta.get_history`.
- Archivio SQLite interno con upsert per fornitura e periodo.
- Importatore non distruttivo per `bollette.db` e `bollette_gas.db`: legge le tabelle legacy `bollette_storico` e `bollette_gas_storico`, senza scrivere sui database sorgenti. L'importazione iniziale viene tentata solo se il nuovo archivio della relativa fornitura è vuoto.
- Traduzioni italiane, documentazione dei servizi e GitHub Actions.
- 13 test unitari per formule, input, periodi, persistenza e importazione SQLite legacy luce/gas.
- Card elettricità e sorgenti originali conservati senza redesign.

## Limiti ancora aperti

- La configurazione degli input numerici è ora guidata, una voce alla volta, con selettori nativi per entità, valore fisso e formula.
- L'importatore legacy è stato testato con fixture sintetiche, non ancora con una copia reale dei database dell'utente.
- Le formule tariffarie di calcolo non sono definite nel configuration.yaml disponibile: sono richiamati sensori di calcolo esterni. Non vengono inventate.
- Le card Lovelace e i relativi editor visuali non sono ancora implementati.
- Card gas e quattro automazioni precedentemente condivise non risultano presenti tra i file recuperabili della Library; vanno recuperate prima del porting fedele.
- Mancano test end-to-end con Home Assistant avviato e verifica grafica pixel-level.

## Migrazione e sicurezza dei dati

Il nuovo archivio è `/config/bollette/history.db`. I database esistenti `/config/bollette/bollette.db` e `/config/bollette/bollette_gas.db` vengono aperti in sola lettura durante l'importazione. Non vengono cancellati né modificati. La migrazione va comunque verificata su copie reali prima di una release.

## Stato release

**Non installare ancora in produzione e non pubblicare una release HACS.** Il branch è un backend in sviluppo, non una release completa.
