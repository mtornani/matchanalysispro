# Harness del Radar

Guida per chi (o per quale agente) modifica il Radar. Lo scopo è aggiungere dati senza riscrivere le pagine a mano e senza rompere ciò che è già pubblico.

## Prima di dichiarare finito

Dalla radice del repo:

```
python3 radar/build.py
python3 -m unittest tests.test_radar
```

Entrambi devono uscire senza errori.

## Uscite riservate agli abbonati (dal novembre 2026)

Questo repo è pubblico e GitHub Pages pubblica tutto `main`: qualsiasi file qui dentro è leggibile da chiunque, anche nella cronologia git.

- Un’uscita a pagamento (`"public": false`) **non entra mai** in `radar/releases/`: sta in una cartella privata fuori dal repo, indicata da `RADAR_PRIVATE_DIR` (struttura `releases/YYYY-MM-<ambito>/release.json`, CSV, note).
- `python3 radar/build.py` fallisce se trova nel repo un’uscita non pubblica. Con `RADAR_PRIVATE_DIR` impostato valida anche le uscite private e scrive il grafo completo in `$RADAR_PRIVATE_DIR/graph/graph.full.json`; `radar/graph/graph.json`, `graph.public.json` e `radar/did/` contengono solo uscite pubbliche.
- Nel repo può stare solo la **vetrina** dell’uscita (`radar/uscita-NN/index.html`, e la stessa vetrina in inglese in `en/radar/uscita-NN/index.html`): metodo in breve, numeri, una scheda d’esempio, link all’accesso stagione della stessa lingua.
- Prima di un merge: `RADAR_PRIVATE_DIR=… python3 -m unittest tests.test_radar` controlla che nessun file aggiunga, rispetto a `origin/main`, nomi delle uscite private (eccetto la scheda d’esempio).
- Mai fare merge di un ramo che ha avuto i dati privati nella cronologia: ripartire da `main`.

## Come si aggiunge un’uscita

1. Crea `radar/releases/YYYY-MM-<ambito>/` se l’uscita è pubblica, altrimenti `$RADAR_PRIVATE_DIR/releases/YYYY-MM-<ambito>/`.
2. Scrivi `release.json` con lo stesso schema di `radar/schema/release.schema.json`.
3. Ogni scelta ha un id nuovo e stabile (`U02-001`, …, oppure `E02-001`). Non riutilizzare id di uscite precedenti. Le voci `E01` dell’errata di ottobre sono correzioni sui dati, non gli id delle dieci scelte pubbliche (`U01-001`–`U01-010`).
4. Se le regole sono le stesse, `method_version` resta `v1`. Se cambi un criterio, crea `radar/method/v2.md` datato: vale solo da questa uscita in poi.
5. Non inventare giocatori, fonti o risultati di verifica.
6. Non modificare `radar/accesso/` né i prezzi.

## Cosa non si tocca

- Le scelte già pubblicate non si riscrivono.
- Una correzione è un file datato aggiuntivo (modello: `release_01_errata_20261019.csv`).
- Non cambiare la copia della landing `radar/accesso/` (prezzo, testi, mailto).
- Non pubblicare HTML di un’uscita a pagamento senza ok esplicito.

## Prove extra (video e altro)

Le prove stanno in `radar/evidence/` e usano `radar/schema/evidence.schema.json`. Si agganciano a un `player_id` già esistente. Un partner (per esempio K-Sport) può aggiungere una clip: non cambia punteggi né scelte.

## Pagine pubbliche

Questo mattone non rigenera `radar/index.html`. La prova di ottobre e la landing restano scritte a mano finché un passo successivo non collegherà il generatore alle pagine, senza cambiarne il contenuto visibile.


## Grafo di conoscenza

`python3 radar/build.py` scrive anche `radar/graph/graph.json` (tutto ciò che è nel repo, quindi solo uscite pubbliche) e `radar/graph/graph.public.json` (solo uscite con `"public": true`). Il grafo con le uscite private va solo in `$RADAR_PRIVATE_DIR/graph/graph.full.json`. Il mock di interfaccia legge il grafo pubblico.

Nodi: giocatore, scelta (`U01-001`, …), club, uscita, metodo, verifica, prova, competizione, girone.

Un giocatore è lo stesso nodo se il nome, dopo la normalizzazione (accenti e maiuscole), coincide. È un’identità provvisoria, la stessa idea del matching di ABoringBot ma senza data di nascita: non unire nomi diversi finché non c’è una conferma più forte. Gli id di scelta restano quelli pubblicati; se la stessa persona ricompare prende un nuovo id di scelta e si collega allo stesso nodo giocatore.

La pagina `radar/did/` è il mock dell’interfaccia. Non modificare `radar/accesso/` né `radar/index.html` da questo flusso.
