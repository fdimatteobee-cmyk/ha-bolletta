# Servizi snapshot e storico

Il backend registra snapshot in `/config/bollette/history.db`, separato dai database legacy `bollette.db` e `bollette_gas.db`. In questa fase non modifica né sovrascrive i database esistenti.

## `bolletta.create_snapshot`

Crea o aggiorna lo snapshot del periodo indicato. Il servizio è utilizzabile da automazioni, script o dashboard.

Esempio luce:

    action: bolletta.create_snapshot
    data:
      supply: electricity
      period_key: "2026-11"
      period_label: "NOVEMBRE-DICEMBRE 2026"
      source: manual
      values:
        consumption: 410.5
        bill_total: 169.14

Esempio gas:

    action: bolletta.create_snapshot
    data:
      supply: gas
      period_key: "2026-11"
      period_label: "NOVEMBRE-DICEMBRE 2026"
      source: import
      values:
        consumption: 19
        bill_total: 58.99

Se `captured_at` non è specificato, viene usata la data/ora locale di Home Assistant. La chiave primaria è fornitura + periodo: un nuovo snapshot dello stesso periodo aggiorna il precedente, coerentemente con il modello storico bimestrale attuale.

## `bolletta.get_history`

Servizio con risposta, per recuperare gli ultimi periodi:

    action: bolletta.get_history
    data:
      supply: gas
      limit: 6
    response_variable: history

La risposta contiene `supply` e `records`; ogni record include periodo, data di acquisizione, fonte e mappa `values`.

## Stato della migrazione

Questo archivio è il nuovo formato interno dell'integrazione. La migrazione dai database esistenti `bollette.db` e `bollette_gas.db` richiede ancora l'ispezione del loro schema effettivo e sarà realizzata come procedura di importazione non distruttiva. Non cancellare i database legacy.

## Snapshot automatici di fine bimestre

Con una fornitura configurata, l'integrazione controlla il calendario alle 23:59. L'ultimo giorno dei mesi pari (febbraio, aprile, giugno, agosto, ottobre e dicembre) salva i valori live del relativo periodo con fonte `automatic`.

I binding predefiniti leggono i sensori di calcolo correnti, non i sensori "Vista" che cambiano quando si seleziona un periodo storico. Se il totale bolletta non è disponibile, lo snapshot automatico viene saltato e registrato nel log: non viene salvato un totale fittizio pari a zero.

Lo snapshot automatico è per fornitura e periodo; un successivo snapshot manuale dello stesso periodo aggiorna il record, mantenendo il modello di un record per bimestre.
