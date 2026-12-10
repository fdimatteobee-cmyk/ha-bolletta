# Configurazione degli input

Il backend espone sensori nativi per le voci di luce e gas. Ogni voce può essere configurata come:

- **entity**: legge lo stato numerico di un'entità Home Assistant (campo entity_id);
- **fixed**: usa un valore costante (campo value);
- **formula**: valuta un'espressione aritmetica sicura (campo formula) usando i valori già risolti, identificati con il nome della chiave.

Esempio per una fornitura elettrica:

    {
      "consumption": {"mode": "entity", "entity_id": "sensor.totale_consumi_bimestrale"},
      "bill_total": {"mode": "fixed", "value": 95.50},
      "taxable_amount": {"mode": "formula", "formula": "consumption_cost + fixed_costs"}
    }

La configurazione si modifica da Impostazioni → Dispositivi e servizi → HA Bolletta → Configura. Le chiavi ammesse sono elencate in custom_components/bolletta/const.py e docs/ENTITY_CONTRACT.md.

**Limite di questa fase:** le formule tariffarie originali non sono ancora incluse. Non vengono precompilate né dedotte da esempi. Un input non configurato resta unknown; un input configurato ma non risolvibile espone l'errore negli attributi del sensore. Il configuratore JSON è provvisorio: l'editor visuale Lovelace e l'editor guidato per ogni singolo input restano da realizzare.
