# Audit del porting Lovelace elettricità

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

## Blocco noto

Il frontend non può essere considerato completo finché il backend non fornisce la lettura storica per periodo e la serie annuale, e finché non è disponibile un ambiente Home Assistant di test per verificare il rendering reale di `custom:button-card`. La card gas e le quattro automazioni richiedono inoltre l'archiviazione dei rispettivi sorgenti originali prima del porting.
