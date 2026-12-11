# Audit del porting Lovelace elettricità e gas

## Sorgente e vincolo di fedeltà

Il sorgente di riferimento è `legacy/electricity-card-original.yaml` (616 righe, `custom:button-card`). È conservato senza modifiche. Il porting non deve ridisegnare la card: dimensioni, spaziature, gradienti, colori, tipografia, icone, grafico ad anello, barre annuali, sezioni di dettaglio e navigazione devono restare quelli del sorgente.

La card usa template JavaScript di `button-card` e card annidate. La strategia compatibile con la fedeltà visiva è riutilizzare la configurazione originale come template e applicare un adattatore ai riferimenti alle entità, invece di riscrivere il markup in un componente grafico diverso.

## Dipendenze individuate

Entità lette dal sorgente:

| Entità legacy | Ruolo | Campo dell'integrazione |
|---|---|---|
| `sensor.bolletta_vista_totale_bolletta` | Entità principale / totale | `bill_total` |
| `sensor.bolletta_vista_totale_consumi_bimestre` | Consumo bimestrale | `consumption` |
| `sensor.bolletta_vista_subtotale_quota_consumi` | Subtotale consumi | `consumption_cost` |
| `sensor.bolletta_vista_quota_vendita_energia` | Vendita energia | `supply_cost` |
| `sensor.bolletta_vista_quota_spesa_rete_e_oneri` | Rete e oneri | `network_cost` |
| `sensor.bolletta_vista_totale_costi_fissi` | Costi fissi | `fixed_costs` |
| `sensor.bolletta_vista_quota_fissa_bimestrale` | Quota fissa | `fixed_fee` |
| `sensor.bolletta_vista_quota_potenza_6kw_bimestrale` | Quota potenza | `power_fee` |
| `sensor.bolletta_vista_imponibile_iva` | Imponibile | `taxable_amount` |
| `sensor.bolletta_vista_totale_imposte_e_accise` | Imposte e accise | `taxes_total` |
| `sensor.bolletta_vista_iva` | IVA | `vat` |
| `sensor.bolletta_vista_accise` | Accise | `excise` |
| `sensor.bolletta_vista_canone_rai` | Canone RAI | `rai_fee` |
| `sensor.bolletta_vista_periodo` | Etichetta periodo selezionato | `period_label` |

Dipendenze aggiuntive, non riconducibili a un singolo input numerico:

- `input_select.bolletta_periodo_visualizzato`: stato di selezione e navigazione tra i periodi.
- `sensor.bollette_grafico_12_mesi`: attributi `labels` e `totale_bolletta` usati per disegnare le sei barre e selezionare un periodo.
- Servizi `input_select.select_next`, `input_select.select_previous` e `input_select.select_option`.

## Conseguenza architetturale

La sola rimappatura dei 14 sensori non basta a mantenere tutte le funzioni. L'integrazione deve esporre una sorgente storica selezionabile e una serie annuale coerente con i record dello snapshot store. La selezione deve aggiornare insieme periodo mostrato, valori della bolletta e barra evidenziata. Non si deve mai mostrare il totale corrente insieme a dettagli storici, o viceversa.

Il wrapper Lovelace dovrà quindi:

1. ricevere la fornitura e le opzioni della card;
2. risolvere le entità metriche configurate dall'utente;
3. ottenere i record storici dal backend per il periodo selezionato;
4. generare i dati annuali per il grafico;
5. inoltrare le azioni di navigazione alla selezione interna della card;
6. delegare il rendering al sorgente originale `button-card`, conservando i template e gli stili.

## Criteri di accettazione per la card elettrica

- Il sorgente originale resta archiviato e non viene riscritto durante il porting.
- La configurazione visuale permette di associare gli input senza richiedere YAML manuale.
- Entità, valori fissi e formule restano configurabili dal wizard dell'integrazione.
- Navigazione precedente/successivo e selezione delle barre cambiano il periodo dei dati, non solo l'evidenziazione grafica.
- Il totale, i dettagli, le percentuali e il grafico sono calcolati dallo stesso record di periodo.
- La verifica grafica confronta screenshot a parità di viewport e dati. Fino a tale verifica non si dichiara raggiunta la fedeltà pixel-level.

## Stato del wrapper elettricità

È stato aggiunto `custom_components/bolletta/www/bolletta-card.js`: crea la card figlia dal modulo generato, passa gli stati legacy sintetici, intercetta i tre servizi `input_select` usati dalla card e inoltra la navigazione al servizio storico. Il wrapper mostra il bimestre corrente o l'ultimo snapshot all'apertura e mantiene distinti i dati live dagli snapshot. L'editor visuale permette di scegliere il periodo iniziale. La risorsa principale è servita dall'integrazione; la registrazione in Lovelace è descritta in `docs/FRONTEND_INSTALL.md`.

Il servizio storico normalizza anche i nomi delle colonne importate dai vecchi database (ad esempio `totale_bolletta_stimata`) verso il contratto `bill_total`, così i vecchi snapshot possono essere letti dalla card senza migrare o riscrivere il database sorgente. La navigazione include anche i bimestri di calendario senza snapshot: in quel caso la card segnala l'assenza dei dati ma resta visibile, così si può continuare a navigare senza restare bloccati.

## Card gas: dipendenze e wrapper iniziale

Il sorgente gas è conservato in `legacy/gas-card-original.yaml`. Le entità sintetiche fornite dal wrapper `www/bolletta-gas-card.js` sono:

| Entità legacy | Campo storico |
|---|---|
| `sensor.bolletta_gas_vista_totale` | `bill_total` |
| `sensor.bolletta_gas_vista_consumi` | `consumption` |
| `sensor.bolletta_gas_vista_subtotale_consumi` | `consumption_cost` |
| `sensor.bolletta_gas_vista_vendita` | `supply_cost` |
| `sensor.bolletta_gas_vista_rete_oneri` | `network_cost` |
| `sensor.bolletta_gas_vista_costi_fissi` | `fixed_costs` |
| `sensor.bolletta_gas_commercializzazione_fissa` | `fixed_fee` |
| `sensor.bolletta_gas_rete_fissa` | `network_fixed_fee` |
| `sensor.bolletta_gas_vista_imponibile` | `taxable_amount` |
| `sensor.bolletta_gas_vista_imposte_iva` | `taxes_total` |
| `sensor.bolletta_gas_vista_iva` | `vat` |
| `sensor.bolletta_gas_vista_accise` | `excise` |

Dipendenze di periodo e grafico:

- `input_select.bolletta_gas_periodo_visualizzato`: selezione e navigazione.
- `sensor.periodo_bolletta_gas_corrente`: riferimento al periodo live, necessario per l'etichetta "Bimestre in corso" / "Bolletta reale".
- `sensor.bollette_gas_grafico_12_mesi`: attributi `labels` e `totale_bolletta` per le sei barre.
- Servizi `input_select.select_next`, `input_select.select_previous` e `input_select.select_option`.

La card gas originale usa i sensori non-`vista` `sensor.bolletta_gas_commercializzazione_fissa` e `sensor.bolletta_gas_rete_fissa` per il breakdown. Il wrapper fornisce questi ID sintetici dai campi `fixed_fee` e `network_fixed_fee` del periodo selezionato, così i dettagli storici non vengono mescolati ai valori live. Questo è un adattamento del binding dati, non una modifica grafica.

Il wrapper gas riutilizza la configurazione originale attraverso `loadCardHelpers()`, ha un editor visuale del periodo iniziale e applica lo stesso contratto storico/live della card elettrica. I test Node verificano registrazione, risposta servizio per supply gas, sensori sintetici, quote fisse, navigazione, periodi senza snapshot e editor.

## Blocco noto

Entrambi i wrapper non sono ancora verificati in un'istanza Home Assistant reale. Restano da provare il caricamento dinamico di `custom:button-card`, l'API di risposta del servizio nell'ambiente HA effettivo, la propagazione degli stati sintetici, la navigazione e il confronto screenshot. La card gas e le quattro automazioni sono ora archiviate in `legacy/`; le automazioni sono riferimenti di audit, non vengono attivate automaticamente.

## Strategia tecnica del wrapper (verificata sulla documentazione HA)

La documentazione ufficiale del frontend conferma che una custom card può creare una card interna tramite `window.loadCardHelpers()` e `helpers.createCardElement(config)`, assegnandole l'oggetto `hass`. Questo permette di mantenere il renderer `custom:button-card` e i suoi template JavaScript originali, invece di duplicare il layout in un nuovo componente.

### Decisioni vincolanti

- Il wrapper non deve ricostruire HTML, CSS, SVG o grafici della card elettrica.
- La configurazione originale deve essere convertita in un oggetto JavaScript in fase di build, non interpretata con un parser YAML globale non documentato nel browser.
- La conversione deve essere deterministica e verificabile: il file YAML in `legacy/` resta la fonte canonica; l'artefatto JS è generato e non modificato a mano.
- Il wrapper deve creare la card figlia attraverso `loadCardHelpers`, impostare `hass` a ogni aggiornamento e propagare gli errori leggibili se la risorsa `custom:button-card` non è disponibile.
- Il wrapper deve clonare la configurazione prima di applicare qualsiasi sostituzione: Home Assistant congela la configurazione ricevuta dalla dashboard.
- La risorsa frontend va servita tramite `hass.http.async_register_static_paths` e registrata come modulo Lovelace; la registrazione deve essere idempotente e non deve duplicare risorse ai reload dell'integrazione.

### Dati e navigazione

La card figlia originale legge lo stato globale tramite espressioni `states['...']`. Un semplice cambio della proprietà `entity` non è sufficiente: il wrapper deve fornire un set coerente di stati compatibili con gli ID legacy, inclusi periodo selezionato e serie annuale. La sorgente storica deve essere la stessa per totale, dettagli e grafico.

La chiamata a `bolletta.get_history` è un servizio con risposta obbligatoria. Il frontend dovrà usare una chiamata di servizio con `return_response: true`, gestire caricamento/errore e aggiornare la card figlia solo dopo aver ricevuto la risposta. I pulsanti precedente/successivo e le barre dovranno aggiornare `period_key` e richiedere nuovamente la vista; non è accettabile limitarsi a cambiare l'evidenziazione.

Il servizio espone anche `current_period`, `current_values` e `current_errors`. Sono dati live separati dagli snapshot: il wrapper li userà soltanto quando il periodo selezionato coincide con `current_period.period_key`. Per un periodo passato userà solo il record `selected`; se manca, dovrà mostrare uno stato senza dati e non ripiegare sui sensori live. Questo copre anche il caso in cui il bimestre corrente non abbia ancora uno snapshot.

### Editor visuale

La card elettrica e quella gas avranno editor separati. Ogni editor deve produrre `config-changed` con configurazione completa e includere almeno la scelta della fornitura e l'associazione delle entità richieste. Nessuna configurazione essenziale deve dipendere dall'editor YAML. I valori fissi e le formule sono già configurati nel wizard dell'integrazione: l'editor Lovelace non deve duplicare o sovrascrivere tali regole.

### Blocco di fedeltà

La strategia di riuso è stata verificata a livello di API pubblica documentata, ma non ancora in un'istanza HA. Restano da verificare la disponibilità effettiva di `custom:button-card`, la propagazione degli stati sintetici alla card figlia, il comportamento delle azioni di navigazione e il confronto screenshot. Nessuna dichiarazione di fedeltà visiva è valida prima di questi test.

