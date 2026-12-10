# Roadmap di implementazione

## Phase 0 — sorgenti e primitive di dominio — completata

- Card elettricità e configurazione originale conservate come riferimenti immutabili.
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
- Audit delle dipendenze della card elettrica e helper/test per costruire la vista storico senza mescolare i periodi.

Da completare: test su copie reali dei database, test end-to-end con Home Assistant e migrazione validata con rollback.

## Phase 2 — recupero completo delle fonti

- Definizioni originali dei sensori/formule tariffarie di luce e gas, non incluse nel configuration.yaml recuperato.
- Script `init_bollette_db.py`, `snapshot_bolletta.py`, `snapshot_bolletta_gas.py`.
- Verifica e archiviazione nel repository della card gas e delle quattro automazioni già condivise nella conversazione.
- Verifica delle opzioni input_select e delle unità di misura, inclusa la distinzione tra m³ e Smc.

## Phase 3 — frontend Lovelace

- Compilatore deterministico YAML → modulo JS per la card elettricità; conversione verificata in CI e artefatto generato pubblicato dal workflow.
- Wrapper iniziale della card elettricità implementato: riuso del renderer `custom:button-card` tramite `loadCardHelpers()`, stati sintetici, storico/live separati, navigazione e editor visuale del periodo iniziale. Da verificare in Home Assistant e con screenshot.
- Generare la configurazione JS dalla sorgente YAML in fase di build; niente parser YAML globale non documentato nel browser.
- Servire e registrare la risorsa Lovelace in modo idempotente; fornire stati legacy sintetici coerenti con il periodo storico selezionato.
- Portare la card gas dal suo sorgente originale, senza disegnare una sostituta.
- Due tipi di card distinti, adattatore dati condiviso ed editor visuali.
- YAML ancora supportato; l'editor visuale deve serializzare lo stesso modello di configurazione.
- Diff del sorgente e confronto screenshot per proteggere la grafica.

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
