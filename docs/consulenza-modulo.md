# Modulo di /consulenza/: invio tramite Formspree

Pagina: `consulenza/index.html` · stile: `assets/consulenza.css` · logica: `assets/consulenza.js` (nessuna dipendenza).
Link pubblico previsto: https://www.matchanalysispro.online/consulenza/

## Stato (deciso da Mirko il 12/12/2026)

L'endpoint è attivo su Formspree:

```html
<form id="richiesta-form" ... action="mailto:mirkotornani@gmail.com?subject=Richiesta%20consulenza%20-%20matchanalysispro.online" method="post" enctype="text/plain" data-endpoint="https://formspree.io/f/xpprpgrr" ...>
```

All'invio:

1. il browser controlla i campi obbligatori e il consenso privacy;
2. se la persona sceglie «Archivio partite multi-campionato» e «Video dall'alto: No», appare il riquadro che indica Wyscout e l'invio è bloccato;
3. altrimenti lo script fa una POST del modulo (`multipart/form-data`) a `https://formspree.io/f/xpprpgrr` con header `Accept: application/json`, così Formspree risponde in JSON senza redirect;
4. risposta 2xx: il modulo si svuota e compare «Richiesta ricevuta. Ti rispondo per iscritto al contatto che hai indicato.»;
5. errore di rete o risposta non 2xx: compare il messaggio di errore con il link `mailto:` alla mail di Mirko, con le risposte già scritte.

Senza JavaScript il form usa `action="mailto:..."` con `method="post"` e `enctype="text/plain"`: la richiesta parte dalla email della persona verso `mirkotornani@gmail.com`.

## Campi inviati a Formspree

`nome`, `club_ruolo`, `bisogno` (`verifica-club` · `archivio` · `altro`), `video_alto` (`si` · `no` · `non-so`), `contatto`, `urgenza` (`settimana` · `mese` · `esplorazione`), `consenso` (`si`), più `_subject` («Richiesta consulenza - matchanalysispro.online»), `fonte=consulenza` e la trappola antispam `_gotcha` (deve restare vuota: se è piena il browser non invia; Formspree riconosce `_gotcha`).

- Il ramo di uscita è solo lato client: Formspree non vedrà mai richieste «archivio + video No» da browser.
- Il controllo lead del mattino può distinguere queste richieste dall'oggetto o da `fonte=consulenza`.

## Privacy

La riga privacy della pagina nomina Formspree come servizio che riceve il modulo e lo consegna per email. Phobos non è nominato in pagina: non gestisce il modulo. Se in futuro l'endpoint cambiasse fornitore, va aggiornato il nome nella riga privacy.

## Prove

Non inviare richieste di prova a `https://formspree.io/f/xpprpgrr`: finirebbero nella casella lead di Mirko. Per provare il comportamento nel browser si intercetta la richiesta (route Playwright) o si punta `data-endpoint` a un indirizzo finto.

## Rigenerare i PDF d'esempio

`python3 tools/genera_esempi_consulenza.py` (Playwright + Chrome). I dati sono quelli letti il 12/12/2026; se si cambia la data di lettura va riletta la fonte.

Fonti usate (tutte rilette il 12/12/2026): FSGC Grandoni `/it/giocatore/grandoni-andrea/69`, Zafferani `/it/giocatore/zafferani-tommaso/74`, Lunadei `/it/giocatore/lunadei-lorenzo/53` (link dal repo `mtornani/alpha-01`, `docs/giro-minimo-san-marino.md`) e rosa `https://www.lafiorita.sm/squadra-calcio/`.
