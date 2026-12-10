# Stato dello sviluppo

La repository sta migrando una configurazione Home Assistant esistente verso un'integrazione dedicata.

## Milestone completate in questo branch

- Manifest Home Assistant e metadati HACS.
- Config flow per creare una fornitura luce o gas.
- Piattaforma sensori nativi con una voce per ciascun dato previsto.
- Binding iniziali ai sensori legacy "Vista" già presenti nella configurazione dell'utente.
- Periodo selezionato esposto come sensore testuale.
- Override per input numerici: entità, valore fisso o formula aritmetica sicura.
- Reload dell'integrazione quando cambiano le opzioni.
- Traduzioni italiane.
- GitHub Actions: compilazione e test unitari del core superati sul branch.
- File YAML originali preservati come riferimenti immutabili.

## Limiti attuali

- L'editor opzioni JSON è provvisorio; manca il configuratore guidato per ogni input.
- Non sono ancora implementati snapshot, import storico, migrazione SQLite e servizi.
- Le formule tariffarie originali non sono definite nel file di configurazione disponibile: non vanno inventate.
- Mancano le due card Lovelace e i rispettivi editor visuali.
- La card gas e le quattro automazioni sono state condivise nella conversazione precedente, ma i relativi messaggi originali non sono presenti tra gli allegati/file recuperabili in questa sessione. Vanno recuperati prima del porting, senza ricostruzioni grafiche o funzionali arbitrarie.
- Non è ancora stato eseguito un test end-to-end su una vera installazione Home Assistant.

## Stato release

**Non installare ancora in un'istanza Home Assistant di produzione e non pubblicare una release HACS.** Il branch è una milestone di backend iniziale, non un prodotto completo.
