# Card Lovelace elettricità e gas: installazione e configurazione

## Prerequisiti

- Integrazione HA Bolletta installata e configurata per la fornitura da visualizzare.
- Risorsa frontend **custom:button-card** già installata e caricata in Home Assistant. Entrambe le card Bolletta riutilizzano deliberatamente quel renderer per conservare i layout originali.
- File frontend generati presenti nel pacchetto dell'integrazione.

## Registrare le risorse

Dopo aver riavviato Home Assistant:

1. Aprire **Impostazioni → Dashboard → Risorse**.
2. Aggiungere `/bolletta/bolletta-card.js` come **Modulo JavaScript** per la card elettrica.
3. Aggiungere `/bolletta/bolletta-gas-card.js` come **Modulo JavaScript** per la card gas.
4. Ricaricare la dashboard (eventualmente con refresh completo del browser).

Le risorse vengono servite dall'integrazione. Non aggiungere direttamente `legacy-electricity-config.js` o `legacy-gas-config.js`: sono moduli interni importati dalle risorse principali.

## Aggiungere la card elettrica

Dall'editor della dashboard, aggiungere una card manuale e selezionare **HA Bolletta — Energia elettrica**. Nell'editor visuale scegliere il periodo iniziale:

- **Bimestre in corso**: mostra la stima live della fornitura elettrica.
- **Ultima bolletta salvata**: apre l'ultimo snapshot disponibile.

Configurazione YAML equivalente:

```yaml
type: custom:bolletta-electricity-card
initial_period: current
```

Usare `initial_period: latest` per aprire l'ultima bolletta salvata.

## Aggiungere la card gas

Aggiungere una card manuale e selezionare **HA Bolletta — Gas naturale**. L'editor visuale offre le stesse due scelte:

- **Bimestre in corso**: mostra la stima live del gas.
- **Ultima bolletta salvata**: apre l'ultimo snapshot gas disponibile.

Configurazione YAML equivalente:

```yaml
type: custom:bolletta-gas-card
initial_period: current
```

Usare `initial_period: latest` per aprire l'ultimo snapshot gas.

## Comportamento storico comune

- Le frecce navigano tra il bimestre corrente e i periodi precedenti.
- Le sei barre mostrano gli ultimi sei bimestri di calendario; un periodo senza snapshot resta senza importo.
- Selezionare una barra storica apre i dati di quello snapshot, senza mescolarli con i valori live.
- Il bimestre corrente usa i sensori live configurati nell'integrazione, anche se non è ancora stato creato uno snapshot.
- Se non esistono dati per il periodo richiesto, la card mostra un messaggio invece di riutilizzare silenziosamente un altro periodo.

## Limiti della versione in sviluppo

I wrapper riutilizzano le configurazioni originali e i relativi renderer, ma non sono ancora stati verificati in un'istanza Home Assistant reale. La fedeltà grafica non è dichiarata pixel-perfect finché entrambe le card non vengono confrontate con gli originali a parità di dati e viewport.
