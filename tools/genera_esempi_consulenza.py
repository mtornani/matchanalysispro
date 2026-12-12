#!/usr/bin/env python3
"""Genera i due PDF d'esempio di /consulenza/ (A4, una pagina) con Chromium headless.

Uso: python3 tools/genera_esempi_consulenza.py
Richiede: playwright (chromium). I dati sono quelli letti il 12/12/2026 dalle fonti citate:
se cambiano, va riletta la fonte e cambiata la data di lettura, non il testo a memoria.
"""
import html
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "consulenza" / "esempi"
LETTURA = "12/12/2026"
FIRMA = "Mirko Tornani · allenatore UEFA B · San Marino · mirkotornani@gmail.com · www.matchanalysispro.online/consulenza/"

CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font:10.5pt/1.5 Georgia,Gelasio,'Times New Roman',serif;color:#1c1c1c;background:#fafaf7;width:210mm;height:297mm;padding:18mm 20mm 14mm;position:relative}
.sans{font-family:-apple-system,'Segoe UI',Helvetica,'Liberation Sans',Arial,sans-serif}
.top{display:flex;justify-content:space-between;border-bottom:1px solid #dcdcd6;padding-bottom:8px;font-size:9pt;color:#5a5a5a}
.top b{color:#1c1c1c}
.kick{font-size:8.5pt;font-weight:600;color:#5a5a5a;margin:14mm 0 3mm;letter-spacing:.02em}
h1{font-weight:normal;font-size:20pt;line-height:1.22;margin-bottom:4mm}
.esito{font-size:10pt;font-weight:600;color:#1f5f4a;border-top:2px solid #1c1c1c;padding-top:3mm;margin:6mm 0 5mm}
.esito.conf{color:#7a5a12}
h2{font-size:8.5pt;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#1f5f4a;margin:6mm 0 2.5mm}
table{width:100%;border-collapse:collapse;font-size:9.4pt}
th{text-align:left;font-size:8.2pt;font-weight:600;color:#5a5a5a;padding:2mm 2mm 1.5mm 0;border-top:1px solid #dcdcd6;vertical-align:top}
td{vertical-align:top;padding:2.2mm 3mm 2.2mm 0;border-top:1px solid #dcdcd6}
td.k{width:38mm;font-weight:600;white-space:nowrap}
.lk{font-size:8.4pt;color:#5a5a5a;margin-top:1mm}
q{quotes:'«' '»'}
a{color:#1f5f4a;word-break:break-all}
.small{font-size:9pt;color:#5a5a5a}
.note{border-left:2px solid #1f5f4a;padding-left:4mm;font-size:9.4pt;color:#3c3c3c;margin-top:4mm}
.foot{position:absolute;left:20mm;right:20mm;bottom:12mm;border-top:1px solid #dcdcd6;padding-top:3mm;font-size:8.3pt;color:#5a5a5a}
.foot b{color:#1c1c1c}
"""

def a(url):
    u = html.escape(url)
    return f'<a href="{u}">{u}</a>'

def page(titolo, kicker, esito_cls, esito, corpo):
    return f"""<!DOCTYPE html><html lang="it"><head><meta charset="utf-8"><title>{html.escape(titolo)}</title><style>{CSS}</style></head><body>
<div class="top sans"><span><b>Mirko Tornani</b> · Consulenza tecnologica sportiva</span><span>Esempio · Pacchetto A, verifica del club attuale</span></div>
<p class="kick sans">{kicker}</p>
<h1>{titolo}</h1>
<p class="esito sans {esito_cls}">{esito}</p>
{corpo}
<div class="foot sans"><p><b>Firmato Mirko Tornani.</b> Preparato con strumenti di AI per la lettura e il confronto delle fonti; verifica, scelte e firma sono miei.</p><p>{FIRMA}</p></div>
</body></html>"""

FSGC_G = "https://www.fsgc.sm/it/giocatore/grandoni-andrea/69"
FSGC_Z = "https://www.fsgc.sm/it/giocatore/zafferani-tommaso/74"
FSGC_L = "https://www.fsgc.sm/it/giocatore/lunadei-lorenzo/53"
ROSA = "https://www.lafiorita.sm/squadra-calcio/"

conferma = page(
    "Andrea Grandoni e Tommaso Zafferani: club attuale La Fiorita",
    "Esempio di conferma a due fonti · dati pubblici letti il " + LETTURA,
    "",
    "Esito: confermato. Due fonti ufficiali indipendenti indicano lo stesso club, La Fiorita, per entrambi i giocatori.",
    f"""
<h2 class="sans">Fonte 1 · Federazione (FSGC)</h2>
<table class="sans">
<tr><th>Giocatore</th><th>Citazione letterale e link</th></tr>
<tr><td class="k">Andrea Grandoni</td><td>Scheda giocatore, voce «Squadra»: <q>La Fiorita</q><div class="lk">Link: {a(FSGC_G)}</div></td></tr>
<tr><td class="k">Tommaso Zafferani</td><td>Scheda giocatore, voce «Squadra»: <q>La Fiorita</q><div class="lk">Link: {a(FSGC_Z)}</div></td></tr>
</table>
<p class="small" style="margin-top:2mm">Data della fonte: la pagina non riporta una data di aggiornamento; indica la stagione «2026 - 2027». Data di lettura: {LETTURA}.</p>

<h2 class="sans">Fonte 2 · Rosa ufficiale della società (La Fiorita)</h2>
<table class="sans">
<tr><th>Giocatore</th><th>Citazione letterale e link</th></tr>
<tr><td class="k">Andrea Grandoni</td><td>Pagina «CALCIO – La Fiorita 1967», sezione «DIFENSORI»: <q>Andrea Grandoni</q><div class="lk">Link: {a(ROSA)}</div></td></tr>
<tr><td class="k">Tommaso Zafferani</td><td>Pagina «CALCIO – La Fiorita 1967», sezione «CENTROCAMPISTI»: <q>Tommaso Zafferani</q><div class="lk">Link: {a(ROSA)}</div></td></tr>
</table>
<p class="small" style="margin-top:2mm">Data della fonte: la pagina non riporta una data di aggiornamento. Data di lettura: {LETTURA}.</p>

<h2 class="sans">Cosa dice e cosa non dice questa scheda</h2>
<p>Alla data di lettura, federazione e società indicano lo stesso club per entrambi. L’abbinamento tra le due fonti è per nome e cognome: la rosa della società non riporta la data di nascita, la scheda FSGC sì.</p>
<p class="note">La scheda conferma il club attuale alla data di lettura. Non dice nulla su contratto, durata del tesseramento o trasferimenti successivi.</p>
""")

conflitto = page(
    "Lorenzo Lunadei: due fonti ufficiali, due club diversi",
    "Esempio di conflitto segnalato · dati pubblici letti il " + LETTURA,
    "conf",
    "Esito: non confermato. La rosa della società indica La Fiorita, la federazione indica Juvenes Dogana. La scheda non indica un club.",
    f"""
<h2 class="sans">Fonte 1 · Federazione (FSGC)</h2>
<table class="sans">
<tr><th>Giocatore</th><th>Citazione letterale e link</th></tr>
<tr><td class="k">Lorenzo Lunadei</td><td>Scheda giocatore, voce «Squadra»: <q>Juvenes Dogana</q><div class="lk">Link: {a(FSGC_L)}</div></td></tr>
</table>
<p class="small" style="margin-top:2mm">Data della fonte: la pagina non riporta una data di aggiornamento; indica la stagione «2026 - 2027». Data di lettura: {LETTURA}.</p>

<h2 class="sans">Fonte 2 · Rosa ufficiale della società (La Fiorita)</h2>
<table class="sans">
<tr><th>Giocatore</th><th>Citazione letterale e link</th></tr>
<tr><td class="k">Lorenzo Lunadei</td><td>Pagina «CALCIO – La Fiorita 1967», sezione «CENTROCAMPISTI»: <q>Lorenzo Lunadei</q><div class="lk">Link: {a(ROSA)}</div></td></tr>
</table>
<p class="small" style="margin-top:2mm">Data della fonte: la pagina non riporta una data di aggiornamento. Data di lettura: {LETTURA}.</p>

<h2 class="sans">Cosa ho fatto e cosa resta da verificare</h2>
<p>Ho riportato entrambe le citazioni senza scegliere. Nello storico della scheda FSGC compaiono presenze con La Fiorita nelle stagioni 2024 - 2025 e 2025 - 2026: è una possibile spiegazione (rosa non aggiornata), ma è un’ipotesi, non un fatto verificato.</p>
<p class="note">Per chiudere il conflitto serve una terza verifica, per esempio la conferma scritta della società o un controllo successivo delle due pagine. Finché non arriva, il club attuale di questo giocatore resta non confermato.</p>
""")

OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for nome, doc in (("esempio-conferma-grandoni-zafferani.pdf", conferma), ("esempio-conflitto-lunadei.pdf", conflitto)):
        pg = b.new_page()
        pg.set_content(doc, wait_until="load")
        pg.pdf(path=str(OUT / nome), format="A4", print_background=True, prefer_css_page_size=True)
        pg.close()
    b.close()
print("PDF generati in", OUT)
