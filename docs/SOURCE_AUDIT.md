# Audit delle fonti fornite

## File acquisiti e conservati

1. `legacy/configuration-original.yaml` — configurazione Home Assistant di 68,288 byte.
2. `legacy/electricity-card-original.yaml` — card elettricità di 36,364 byte (615 righe).
3. `legacy/gas-card-original.yaml` — card gas completa, ricevuta direttamente in chat e archiviata nel repository.
4. `legacy/automation-gas-snapshot.yaml`, `legacy/automation-gas-refresh-selected.yaml`, `legacy/automation-electricity-snapshot.yaml` e `legacy/automation-electricity-refresh-selected.yaml` — le quattro automazioni originali, archiviate singolarmente per conservarne i sorgenti completi. `legacy/automations-original.yaml` contiene anche una copia raccolta per consultazione.

La card elettricità è stata copiata senza trasformazioni. La card gas è conservata come sorgente di riferimento; durante il porting ogni differenza tecnica sarà limitata ai binding delle entità e verificata con diff. Le quattro automazioni sono conservate come riferimento e non vengono installate automaticamente.

La card elettricità è articolata in `header`, `hero`, `trend`, `breakdown`; contiene navigazione del periodo, donut percentuale, riepilogo €/kWh e kWh, grafico annuale a sei colonne e breakdown economico. La card gas presenta la stessa struttura generale, con tema azzurro, icona fiamma, importo €/Smc, consumi Smc e breakdown delle voci gas.

## Elementi accertati nella configurazione

### Periodizzazione

- Periodi bimestrali: GENNAIO-FEBBRAIO, MARZO-APRILE, MAGGIO-GIUGNO, LUGLIO-AGOSTO, SETTEMBRE-OTTOBRE, NOVEMBRE-DICEMBRE.
- La configurazione distingue periodo corrente e periodi storici.
- Le query SQL costruiscono una serie di sei periodi per il grafico annuale.

### Storico

- Database elettricità: `/config/bollette/bollette.db`, tabella `bollette_storico`.
- Database gas: `/config/bollette/bollette_gas.db`, tabella `bollette_gas_storico`.
- I comandi shell richiamano script esterni `init_bollette_db.py`, `snapshot_bolletta.py` e `snapshot_bolletta_gas.py`.
- I tre file Python non sono inclusi tra gli allegati acquisiti.

### Dati elettricità

- periodo
- consumi bimestrali (kWh)
- subtotale quota consumi
- quota vendita energia
- quota spesa rete e oneri
- totale costi fissi
- quota fissa bimestrale
- quota potenza 6 kW bimestrale
- imponibile IVA
- totale imposte e accise
- IVA
- accise
- canone RAI
- totale bolletta
- serie grafico a sei periodi

### Dati gas

- periodo
- consumi bimestrali (template `m³`; note degli snapshot in Smc)
- quota vendita gas
- rete e oneri
- subtotale consumi
- costi fissi
- quota fissa commercializzazione
- quota fissa rete/oneri
- imponibile
- accise
- IVA
- totale imposte e IVA
- totale bolletta
- serie grafico a sei periodi

La card gas originale usa inoltre i sensori `sensor.bolletta_gas_commercializzazione_fissa` e `sensor.bolletta_gas_rete_fissa` direttamente nel breakdown, mentre le altre voci del breakdown usano i sensori `*_vista_*`. Questo binding va verificato durante il porting: non va corretto silenziosamente perché potrebbe essere un'intenzionale scelta per mostrare i valori live o una dipendenza storica della card.

## Automazioni originali

Le quattro automazioni ricevute:
- creano lo snapshot gas alle 23:55 dell'ultimo giorno del bimestre e aggiornano i sensori SQL correlati;
- aggiornano lo snapshot gas selezionato al cambio del relativo input_select;
- aggiornano lo snapshot elettricità selezionato al cambio del relativo input_select;
- creano lo snapshot elettricità alle 23:55 dell'ultimo giorno del bimestre.

La schedulazione automatica dell'integrazione è stata allineata alle 23:55.

Nel nuovo progetto snapshot automatici e aggiornamento della vista storico sono gestiti dall'integrazione. Le automazioni legacy sono conservate per confronto, ma non devono essere duplicate o importate automaticamente.

## Dati e formule mancanti

La configurazione allegata richiama i sensori sorgente di calcolo, ma non ne contiene le definizioni. In particolare non sono presenti le formule originali dei sensori elettrici e gas. Non sono stati forniti i tre script Python richiamati dai comandi shell. I valori tariffari di esempio negli snapshot non bastano per dedurre tutte le formule.

## Compatibilità visiva: regola di migrazione

Le card originali non vanno riscritte per ragioni estetiche. La migrazione deve mantenere intatti layout, CSS inline, colori, dimensioni, spaziature, icone, testi, grafici e interazioni. Le sole modifiche ammesse al sorgente grafico sono gli adattamenti tecnici indispensabili per sostituire i riferimenti alle entità legacy con il nuovo contratto dati. Ogni modifica dovrà essere verificata con diff e confronto visivo.
