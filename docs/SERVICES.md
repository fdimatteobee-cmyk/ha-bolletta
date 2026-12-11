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

Se `captured_at` non è specificato, viene usata la data/ora del fuso configurato in Home Assistant. Anche il bimestre corrente restituito dal servizio viene calcolato nello stesso fuso. La chiave primaria è fornitura + periodo: un nuovo snapshot dello stesso periodo aggiorna il precedente, coerentemente con il modello storico bimestrale attuale.

## `bolletta.get_history`

Servizio con risposta, per recuperare gli ultimi periodi:

    action: bolletta.get_history
    data:
      supply: gas
      limit: 12
      period_key: "2026-09"
    response_variable: history

La risposta contiene:

- `supply` e `records`: gli snapshot richiesti, dal più recente al meno recente;
- `selected`: lo snapshot del `period_key` richiesto; se `period_key` è omesso, viene selezionato il più recente. Se la chiave richiesta non esiste, il valore è `null` (nessun fallback silenzioso);
- `chart`: fino agli ultimi sei periodi in ordine cronologico, con `period_key`, `period_label` e `total` numerico (o `null` se non disponibile);
- `available_periods`: elenco cronologico delle chiavi e delle etichette disponibili tra i record restituiti;
- `current_period`: chiave ed etichetta del bimestre di calendario in corso;
- `current_values`: valori live dei sensori configurati per la fornitura, oppure `null` se la relativa entry non è caricata;
- `current_errors`: errori di risoluzione degli input live, oppure `null` se la entry non è caricata.

`current_values` non è uno snapshot e non viene inserito nello storico. Il frontend può usarlo per il periodo corrente solo quando la chiave selezionata coincide con `current_period.period_key`; per tutti gli altri periodi deve usare esclusivamente `selected.values`. Così la card può mostrare la stima live anche prima del primo salvataggio automatico di fine bimestre, senza confondere dati correnti e storici.

Il servizio usa un unico record selezionato per i dettagli e una serie ordinata per il grafico, evitando di mescolare i valori di periodi diversi. Il limite accetta da 1 a 120; il default è 12.

## Stato della migrazione

All'avvio, se il nuovo archivio di una fornitura è vuoto, l'integrazione tenta l'importazione non distruttiva dai database legacy `bollette.db` e `bollette_gas.db`. Le sorgenti vengono aperte in sola lettura e non vengono cancellate o modificate. Non cancellare i database legacy.

## Snapshot automatici di fine bimestre

Con una fornitura configurata, l'integrazione controlla il calendario alle 23:55 (ora locale di Home Assistant). L'ultimo giorno dei mesi pari (febbraio, aprile, giugno, agosto, ottobre e dicembre) salva i valori live del relativo periodo con fonte `automatic`.

I binding predefiniti leggono i sensori di calcolo correnti, non i sensori "Vista" che cambiano quando si seleziona un periodo storico. Se il totale bolletta non è disponibile, lo snapshot automatico viene saltato e registrato nel log: non viene salvato un totale fittizio pari a zero.

Lo snapshot automatico è per fornitura e periodo; un successivo snapshot manuale dello stesso periodo aggiorna il record, mantenendo il modello di un record per bimestre.
