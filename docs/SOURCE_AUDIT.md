# Audit delle fonti fornite

## File acquisiti e conservati

1. `legacy/configuration-original.yaml` — configurazione Home Assistant di 68,288 byte.
2. `legacy/electricity-card-original.yaml` — card elettricità di 36,364 byte (615 righe).

La card elettricità è stata copiata senza trasformazioni. La sua struttura grafica è articolata in `header`, `hero`, `trend`, `breakdown`; contiene navigazione del periodo, donut percentuale, riepilogo €/kWh e kWh, grafico annuale a sei colonne e breakdown economico.

## Sorgenti condivise in conversazione

L'utente ha inoltre fornito la card gas completa in `custom:button-card` e quattro automazioni (due gas e due elettricità). Questi sorgenti sono stati condivisi direttamente nei messaggi della conversazione, non come file separati. Devono essere archiviati nel repository byte-per-byte prima del porting: non vanno ricostruiti a memoria né sostituiti con una versione inventata.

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

## Dati e formule mancanti

La configurazione allegata richiama i sensori sorgente di calcolo, ma non ne contiene le definizioni. In particolare non sono presenti le formule originali dei sensori elettrici e gas. Non sono stati forniti i tre script Python richiamati dai comandi shell. I valori tariffari di esempio negli snapshot non bastano per dedurre tutte le formule.

## Compatibilità visiva: regola di migrazione

Le card originali non vanno riscritte per ragioni estetiche. La migrazione deve mantenere intatti layout, CSS inline, colori, dimensioni, spaziature, icone, testi, grafici e interazioni. Le sole modifiche ammesse al sorgente grafico sono gli adattamenti tecnici indispensabili per sostituire i riferimenti alle entità legacy con il nuovo contratto dati. Ogni modifica dovrà essere verificata con diff e confronto visivo.
