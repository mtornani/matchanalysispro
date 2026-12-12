# Modulo di /consulenza/: come funziona l'invio e dove agganciare Phobos

Pagina: `consulenza/index.html` · stile: `assets/consulenza.css` · logica: `assets/consulenza.js` (nessuna dipendenza).
Link pubblico previsto: https://www.matchanalysispro.online/consulenza/

## Oggi (costo zero, funziona subito)

L'attributo `data-endpoint` del form `#richiesta-form` è vuoto. In questo caso, all'invio:

1. il browser controlla i campi obbligatori e il consenso privacy;
2. se la persona sceglie «Archivio partite multi-campionato» e «Video dall'alto: No», appare il riquadro che indica Wyscout e l'invio è bloccato;
3. altrimenti si apre il programma di posta con una email a `mirkotornani@gmail.com`, oggetto «Richiesta consulenza - matchanalysispro.online» e corpo già scritto con le risposte; compare anche un link per riaprirla se il client non parte.

Senza JavaScript il form usa `action="mailto:..."` con `enctype="text/plain"` (meno elegante, ma arriva).

## Agganciare Phobos / un servizio di raccolta moduli

Basta compilare `data-endpoint` con un URL che accetta una POST `multipart/form-data` (Formspree, un Worker Cloudflare, un webhook di Phobos). Nessun altro cambiamento al codice:

```html
<form id="richiesta-form" ... data-endpoint="https://ENDPOINT-DI-PHOBOS" ...>
```

- Metodo: `POST`, header `Accept: application/json`, corpo `FormData`. Risposta 2xx = ricevuta; qualunque altro esito mostra il fallback `mailto:`.
- Campi inviati: `nome`, `club_ruolo`, `bisogno` (`verifica-club` · `archivio` · `altro`), `video_alto` (`si` · `no` · `non-so`), `contatto`, `urgenza` (`settimana` · `mese` · `esplorazione`), `consenso` (`si`), più `_subject`, `fonte=consulenza` e la trappola antispam `_gotcha` (deve restare vuota: se è piena il browser non invia).
- Il ramo di uscita è solo lato client: l'endpoint non vedrà mai richieste «archivio + video No» da browser. Se lo si vuole anche lato server, scartare quella combinazione.
- **Da aggiornare quando si attiva l'endpoint:** il paragrafo Privacy della pagina dice già che, se collegato, i dati transitano dal fornitore del servizio. Se il fornitore è Phobos (servizio terzo), nominarlo nella riga privacy della pagina **solo quando l'endpoint viene effettivamente attivato**. Finché il modulo va via mail, come oggi, la pagina non deve nominare Phobos.
- Il controllo lead del mattino può leggere `fonte=consulenza` per distinguere queste richieste dalle altre.

## Rigenerare i PDF d'esempio

`python3 tools/genera_esempi_consulenza.py` (Playwright + Chrome). I dati sono quelli letti il 12/12/2026; se si cambia la data di lettura va riletta la fonte.

Fonti usate (tutte rilette il 12/12/2026): FSGC Grandoni `/it/giocatore/grandoni-andrea/69`, Zafferani `/it/giocatore/zafferani-tommaso/74`, Lunadei `/it/giocatore/lunadei-lorenzo/53` (link dal repo `mtornani/alpha-01`, `docs/giro-minimo-san-marino.md`) e rosa `https://www.lafiorita.sm/squadra-calcio/`.
