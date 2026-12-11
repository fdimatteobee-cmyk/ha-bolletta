# Checklist prima della release

Questa checklist distingue i controlli automatizzabili dalle verifiche che richiedono l'istanza Home Assistant e le fonti originali.

## Controlli automatici

- [x] Test Python del core e dell'importazione SQLite.
- [x] Test Node delle card elettricità e gas.
- [x] Build deterministica dei sorgenti YAML originali.
- [x] Validazione Home Assistant con hassfest.
- [ ] Validazione HACS senza controlli ignorati.

## Metadati GitHub richiesti da HACS

L'ultima esecuzione HACS segnala che il repository non ha ancora:
- una descrizione GitHub;
- topic validi;
- una licenza che GitHub riesca a identificare tramite SPDX.

Descrizione suggerita (da confermare): "Home Assistant integration and Lovelace cards for electricity and natural gas bill estimates."

Topic suggeriti (da confermare): `home-assistant`, `home-assistant-integration`, `energy`, `electricity`, `natural-gas`, `utility-bills`.

La proprietà licenza non viene impostata automaticamente. Il file `LICENSE` presente nel branch inizia con "MIT License", ma il testo è incompleto rispetto alla licenza MIT standard e GitHub restituisce `NOASSERTION`. Prima di dichiarare una licenza occorre che il titolare del progetto scelga e confermi il testo completo da applicare.

## Verifiche funzionali ancora necessarie

- [ ] Provare setup, options flow, sensori e servizi su una Home Assistant di test.
- [ ] Provare entrambe le card con `custom:button-card` su desktop e mobile.
- [ ] Confrontare screenshot con le card originali, a parità di dati e viewport.
- [ ] Verificare l'importazione su copie dei database SQLite reali, senza modificare gli originali.
- [ ] Recuperare le definizioni delle formule tariffarie e gli script legacy mancanti.
- [ ] Definire ed eseguire il piano di rollback su una copia di configurazione.
- [ ] Verificare installazione e aggiornamento da una versione precedente.

## Regole di sicurezza

- Non installare questo branch sull'istanza Home Assistant in uso per la gestione domestica finché le verifiche funzionali non sono concluse.
- Non eliminare né sovrascrivere i database legacy.
- Non attivare contemporaneamente le vecchie automazioni di snapshot e la nuova integrazione.
- Non pubblicare una release o un tag HACS finché i controlli sopra non sono chiusi.
