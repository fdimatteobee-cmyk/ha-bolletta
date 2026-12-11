# Roadmap di implementazione

## Phase 0 — sorgenti e primitive di dominio — completata

- Card elettricità, card gas, quattro automazioni e configurazione originale conservate come riferimenti.
- Chiavi dati interne indipendenti dagli entity_id legacy.
- Valutatore formule sicuro, risoluzione input entity/fixed/formula, periodi bimestrali e archivio snapshot SQLite.
- Test unitari del core e CI Python 3.12/3.13.

## Phase 1 — backend Home Assistant — prototipo implementato

- Config flow per una fornitura luce e una gas.
- Options flow guidato per configurare ogni input numerico senza JSON manuale.
- Sensori nativi e binding iniziali ai sensori di calcolo correnti esistenti.
- Servizi snapshot manuale/import e lettura storico, con record selezionato esplicito, periodi disponibili, serie cronologica degli ultimi sei bimestri e valori live separati per il bimestre corrente.
- Snapshot automatico a fine bimestre.
- Importatore non distruttivo dai due database SQLite legacy.
- Audit delle dipendenze delle card e helper/test per costruire la vista storico senza mescolare i periodi.

Da completare: test su copie reali dei database, test end-to-end con Home Assistant e migrazione validata con rollback.

## Phase 2 — recupero completo delle fonti

- Card elettricità, card gas e quattro automazioni originali archiviate nel repository.
- Definizioni originali dei sensori/formule tariffarie di luce e gas, non incluse nel configuration.yaml recuperato.
- Script `init_bollette_db.py`, `snapshot_bolletta.py`, `snapshot_bolletta_gas.py`.
- Verifica delle opzioni input_select e delle unità di misura, inclusa la distinzione tra m³ e Smc.

## Phase 3 — frontend Lovelace

- Compilatore deterministico YAML → modulo JS per la card elettricità; conversione, sintassi e riproducibilità verificate in CI; modulo generato incluso nel branch.
- Wrapper iniziale della card elettricità implementato: riuso del renderer `custom:button-card` tramite `loadCardHelpers()`, stati sintetici, storico/live separati, navigazione e editor visuale del periodo iniziale. Test Node automatici superati.
- Risorsa JS servita dall'integrazione con registrazione statica idempotente; aggiunta della risorsa nella dashboard documentata e manuale.
- Wrapper iniziale della card gas implementato riutilizzando il sorgente originale `custom:button-card`, con stati sintetici, storico/live separati, navigazione e editor visuale del periodo iniziale.
- Restano da verificare entrambi i tipi di card in Home Assistant reale, con configurazioni YAML equivalenti e confronto screenshot.
- Test reale Home Assistant, diff del sorgente e confronto screenshot per proteggere la grafica.

## Phase 4 — release e distribuzione

- Manifest, traduzioni, diagnostica e test config-flow.
- Registrazione delle risorse frontend e metadati HACS.
- Documentazione, esempi, guida di migrazione e release workflow.
- Test installazione/aggiornamento su istanza HA pulita e su copie dei dati esistenti.

## Regole non negoziabili

1. Nessuna formula tariffaria dedotta dai soli esempi di bolletta.
2. Nessuno storico legacy eliminato o modificato durante l'import.
3. Nessun redesign delle card.
4. Precedenza entity/fixed/formula esplicita e visibile nell'editor.
5. Dry-run di migrazione e percorso di rollback prima di toccare un'istanza live.
