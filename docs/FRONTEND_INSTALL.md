# Card Lovelace elettricità: installazione e configurazione

## Prerequisiti

- Integrazione HA Bolletta installata e configurata per la fornitura elettrica.
- Risorsa frontend **custom:button-card** già installata e caricata in Home Assistant. La card Bolletta riutilizza deliberatamente quel renderer per conservare il layout originale.
- File frontend generati presenti nel pacchetto dell'integrazione.

## Registrare la risorsa

Dopo aver riavviato Home Assistant:

1. Aprire **Impostazioni → Dashboard → Risorse**.
2. Aggiungere una risorsa con URL `/bolletta/bolletta-card.js`.
3. Selezionare il tipo **Modulo JavaScript**.
4. Ricaricare la dashboard (eventualmente con refresh completo del browser).

La risorsa viene servita dall'integrazione. Non aggiungere direttamente `legacy-electricity-config.js`: è un modulo interno importato dalla risorsa principale.

## Aggiungere la card

Dall'editor della dashboard:

1. Aggiungere una card manuale.
2. Selezionare **HA Bolletta — Energia elettrica**.
3. Nell'editor visuale scegliere il periodo iniziale:
   - **Bimestre in corso**: mostra la stima live della fornitura elettrica.
   - **Ultima bolletta salvata**: apre l'ultimo snapshot disponibile.
4. Salvare.

Configurazione YAML equivalente:

```yaml
type: custom:bolletta-electricity-card
initial_period: current
```

Per aprire l'ultima bolletta salvata usare `initial_period: latest`.

## Comportamento storico

- Le frecce navigano tra il bimestre corrente e gli snapshot disponibili.
- Le sei barre mostrano gli ultimi sei bimestri di calendario; un periodo senza snapshot resta senza importo.
- Selezionare una barra storica apre i dati di quello snapshot, senza mischiarli con i valori live.
- Il bimestre corrente usa i sensori live configurati nell'integrazione, anche se non è ancora stato creato uno snapshot.
- Se non esistono dati per il periodo richiesto, la card mostra un messaggio invece di riutilizzare silenziosamente un altro periodo.

## Limiti della versione in sviluppo

Questa prima implementazione riguarda solo la card elettrica. La card gas e il relativo editor non sono ancora implementati. La fedeltà grafica non è dichiarata pixel-perfect finché il componente non viene verificato in un'istanza Home Assistant con `custom:button-card` e confrontato con la card originale a parità di dati e viewport.
