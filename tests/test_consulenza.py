"""Controlli statici sulla pagina /consulenza/ (regole del brief del 12/12/2026)."""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / "consulenza" / "index.html"
JS = ROOT / "assets" / "consulenza.js"
PDFS = [
    ROOT / "consulenza" / "esempi" / "esempio-conferma-grandoni-zafferani.pdf",
    ROOT / "consulenza" / "esempi" / "esempio-conflitto-lunadei.pdf",
]
TOOL = ROOT / "tools" / "genera_esempi_consulenza.py"


def testo(path):
    return path.read_text(encoding="utf-8")


class ConsulenzaTest(unittest.TestCase):
    def test_pagina_solo_italiano(self):
        html = testo(PAGE)
        self.assertIn('<html lang="it">', html)
        self.assertNotIn('hreflang="en"', html)
        self.assertNotRegex(html, r'lang="en"')

    def test_termini_vietati(self):
        corpo = (testo(PAGE) + testo(JS) + testo(TOOL)).lower()
        for vietato in ("gratis", "gratuit", "free", "senza impegno", "priori", "rebel", "marcolini",
                        "caccavo", "k-sport", "ksport", "agente ai", "agenti ai", "pacchetto b",
                        "bologna fc", "osservatore", "giovanil", "under 1", "u14", "u13",
                        "all'ora"):
            self.assertNotIn(vietato, corpo, vietato)
        # L'unico "Bologna" ammesso è la laurea.
        self.assertEqual(len(re.findall("Bologna", testo(PAGE))), 1)
        self.assertIn("Scienze Motorie</b> (Bologna)", testo(PAGE))

    def test_contenuti_richiesti(self):
        html = testo(PAGE)
        for atteso in ("€150 fisso a scheda", "3 giorni lavorativi", "Allenatore UEFA B",
                       "PFSA Level 1–3", "Scienze Motorie", "imbuto al contrario",
                       "Theseus", "Radar", "ScoutDesk", "Nessuna consulenza a ore",
                       "applico AI e soluzioni per migliorare efficacia ed efficienza delle operazioni calcistiche",
                       "poi controllo e firmo tutto io"):
            self.assertIn(atteso, html, atteso)

    def test_niente_analisi_video_ne_phobos_in_pagina(self):
        html = testo(PAGE)
        corpo = html + testo(ROOT / "assets" / "consulenza.js") + testo(ROOT / "assets" / "consulenza.css")
        for vietato in ("analisi-video", "analisi partita da video", "analisi video", "phobos"):
            self.assertNotIn(vietato, corpo.lower(), vietato)
        # Restano le opzioni previste per il ramo di uscita e per il Pacchetto A.
        for atteso in ('value="verifica-club"', 'value="archivio"', 'value="altro"'):
            self.assertIn(atteso, html, atteso)

    def test_endpoint_formspree_e_privacy(self):
        html = testo(PAGE)
        self.assertIn('data-endpoint="https://formspree.io/f/xpprpgrr"', html)
        privacy = html.split('<div class="privacy">', 1)[1].split("</div>", 1)[0]
        self.assertIn("Formspree", privacy)
        self.assertNotIn("phobos", privacy.lower())
        self.assertIn('Accept: "application/json"', testo(ROOT / "assets" / "consulenza.js"))
        # Senza JavaScript il form ripiega sulla mail.
        self.assertIn('action="mailto:mirkotornani@gmail.com', html)

    def test_prezzo_invariato_su_conflitto(self):
        html = testo(PAGE)
        self.assertIn("Il prezzo resta €150 a scheda anche se le fonti confliggono o non bastano a confermare il club", html)
        self.assertIn("la verifica è il lavoro", html)

    def test_modulo_cinque_campi_e_privacy(self):
        html = testo(PAGE)
        for nome in ("nome", "club_ruolo", "bisogno", "video_alto", "contatto", "urgenza", "consenso"):
            self.assertRegex(html, r'name="%s"' % nome)
        self.assertIn('data-endpoint="https://formspree.io/f/xpprpgrr"', html)
        self.assertIn("mailto:mirkotornani@gmail.com", html)
        self.assertIn("Privacy", html)

    def test_ramo_di_uscita_wyscout(self):
        html = testo(PAGE)
        js = testo(JS)
        self.assertIn('id="uscita-wyscout"', html)
        self.assertIn("Wyscout", html)
        self.assertIn('value="archivio"', html)
        self.assertIn('"archivio"', js)
        self.assertIn('"no"', js)

    def test_link_fsgc_verificati(self):
        corpo = testo(TOOL)
        for url in ("https://www.fsgc.sm/it/giocatore/grandoni-andrea/69",
                    "https://www.fsgc.sm/it/giocatore/zafferani-tommaso/74",
                    "https://www.fsgc.sm/it/giocatore/lunadei-lorenzo/53",
                    "https://www.lafiorita.sm/squadra-calcio/"):
            self.assertIn(url, corpo)
        # L'articolo FSGC del 25/09/2022 non va mai usato.
        self.assertNotIn("2022", corpo)

    def test_pdf_presenti_e_linkati(self):
        html = testo(PAGE)
        for pdf in PDFS:
            self.assertTrue(pdf.exists(), pdf)
            self.assertEqual(pdf.read_bytes()[:5], b"%PDF-")
            self.assertIn("/consulenza/esempi/" + pdf.name, html)

    def test_sitemap(self):
        self.assertIn("https://www.matchanalysispro.online/consulenza/", testo(ROOT / "sitemap.xml"))


if __name__ == "__main__":
    unittest.main()
