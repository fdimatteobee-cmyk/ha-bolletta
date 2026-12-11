# Configurazione degli input

Il backend espone sensori nativi per le voci di luce e gas. Da **Impostazioni → Dispositivi e servizi → HA Bolletta → Configura** si apre una procedura guidata che configura una voce alla volta.

Per ogni input numerico si sceglie una delle tre modalità:

- **Entità Home Assistant**: legge lo stato numerico di un'entità (`entity_id`);
- **Valore fisso**: usa un valore costante (`value`);
- **Formula**: valuta un'espressione aritmetica sicura (`formula`) usando le chiavi dei valori già risolti come variabili.

Esempio di formula: `consumption_cost + fixed_costs`.

Sono supportati numeri, parentesi, operatori `+`, `-`, `*`, `/`, `//`, `%`, `**` e funzioni `abs()`, `min()`, `max()`, `round()`. Non sono ammessi accesso ad attributi, indici, import o esecuzione di codice Python.

Le sorgenti predefinite puntano ai sensori di calcolo correnti della configurazione esistente, non ai sensori "Vista" usati per mostrare periodi storici. Questo evita di acquisire accidentalmente un periodo storico durante lo snapshot automatico.

Il periodo corrente viene letto separatamente dal sensore calendario e non è un input tariffario numerico.

## Formule tariffarie

Le formule originali dei sensori che calcolano i costi non sono definite nel configuration.yaml recuperato: il file richiama sensori come `sensor.quota_vendita_energia`, `sensor.imponibile_iva_bolletta` e `sensor.gas_previsione_bolletta_bimestrale`, ma non contiene le relative definizioni di calcolo. Non vengono quindi dedotte dai valori storici o inventate. L'utente può comunque sostituire ogni input con un valore fisso o una formula esplicita.


Le formule, i valori fissi e gli stati numerici delle entità devono produrre numeri finiti entro il limite supportato: `NaN`, infinito e risultati fuori scala vengono rifiutati, così non contaminano i sensori o gli snapshot SQLite.
