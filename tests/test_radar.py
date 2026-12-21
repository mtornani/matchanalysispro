#!/usr/bin/env python3
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "radar"))
import build  # noqa: E402

RELEASE = ROOT / "radar" / "releases" / "2026-10-girone-d" / "release.json"
VALID_EVIDENCE = ROOT / "tests" / "fixtures" / "evidence_valid.json"
INVALID_EVIDENCE = ROOT / "tests" / "fixtures" / "evidence_invalid.json"
# Scheda d'esempio pubblica di ogni uscita riservata -> vetrine in cui può comparire.
VETRINA_SAMPLES = {
    "U02-001": ("radar/uscita-02/index.html", "en/radar/uscita-02/index.html"),
    "U03-001": ("radar/uscita-03/index.html", "en/radar/uscita-03/index.html"),
}


class RadarTests(unittest.TestCase):
    def test_october_release_validates(self):
        data, errors = build.check_release(RELEASE)
        self.assertEqual(errors, [])
        self.assertEqual(data["id"], "2026-10-girone-d")
        ids = [p["id"] for p in data["picks"]]
        self.assertEqual(ids, [f"U01-{i:03d}" for i in range(1, 11)])
        self.assertEqual(data["picks"][0]["name"], "Mattia Valmori")
        self.assertTrue(all(p["chosen"] for p in data["picks"]))
        self.assertTrue(all(p.get("facts") for p in data["picks"]))
        self.assertTrue(all("http" in f.get("url","") for p in data["picks"] for f in p["facts"]))

    def test_valid_evidence_passes(self):
        known = {p["id"] for p in json.loads(RELEASE.read_text())["picks"]}
        _, errors = build.check_evidence(VALID_EVIDENCE, known)
        self.assertEqual(errors, [])

    def test_invalid_evidence_fails(self):
        known = {p["id"] for p in json.loads(RELEASE.read_text())["picks"]}
        _, errors = build.check_evidence(INVALID_EVIDENCE, known)
        self.assertTrue(errors)

    def test_october_graph(self):
        data = json.loads(RELEASE.read_text())
        graph = build.build_graph([data], [], public_only=True)
        types = {}
        for node in graph["nodes"]:
            types.setdefault(node["type"], []).append(node)
        self.assertEqual(len(types["player"]), 10)
        self.assertEqual(len(types["pick"]), 10)
        self.assertEqual(len(types["release"]), 1)
        self.assertEqual(len(types["check"]), 3)
        ids = {n["id"] for n in types["player"]}
        self.assertIn("player:mattia-valmori", ids)
        self.assertIn("club:castellanzese", {n["id"] for n in types["club"]})
        club_edges = [e for e in graph["edges"] if e["type"] == "plays_for" and e["target"] == "club:castellanzese"]
        self.assertEqual(len(club_edges), 3)
        self.assertEqual(len(types["club"]), 6)

    def test_same_player_reappears_as_one_node(self):
        first = json.loads(RELEASE.read_text())
        second = {
            "id": "2026-11-girone-d",
            "title": "Uscita 02",
            "written": "2026-11-13",
            "season": "2026/27",
            "scope": {"competition": "Serie D", "group": "D"},
            "method_version": "v1",
            "public": False,
            "picks": [
                {"id": "U02-001", "name": "Mattia Valmori", "club": "Castellanzese", "chosen": True}
            ],
        }
        graph = build.build_graph([first, second], [])
        players = [n for n in graph["nodes"] if n["type"] == "player" and n["name"] == "Mattia Valmori"]
        self.assertEqual(len(players), 1)
        public = build.build_graph([first, second], [], public_only=True)
        self.assertFalse(any(n.get("release_id") == "2026-11-girone-d" for n in public["nodes"]))

    def test_repo_releases_are_public(self):
        # GitHub Pages serve tutto main: nel repo solo uscite pubbliche.
        for path in build.repo_release_files():
            self.assertTrue(json.loads(path.read_text()).get("public"), f"{path} non è pubblica")

    def test_repo_graph_has_only_public_releases(self):
        for name in ("graph.json", "graph.public.json"):
            graph = json.loads((ROOT / "radar" / "graph" / name).read_text())
            rel = [n for n in graph["nodes"] if n["type"] == "release"]
            self.assertTrue(rel)
            self.assertTrue(all(n.get("public") for n in rel), name)

    def test_no_private_names_in_public_repo(self):
        # Con RADAR_PRIVATE_DIR impostato: rispetto a origin/main nessun file del repo deve
        # citare più volte di prima un nome delle uscite private (i 40 candidati di ottobre sono
        # già pubblici nella tabella dell'Uscita 01: conta l'aggiunta, non la presenza).
        # Uniche eccezioni: la scheda d'esempio di ciascuna vetrina (U02-001, U03-001).
        if build.PRIVATE_DIR is None:
            self.skipTest("RADAR_PRIVATE_DIR non impostato")
        import subprocess
        base = os.environ.get("RADAR_LEAK_BASE", "origin/main")
        names = set()
        samples = {}  # nome della scheda d'esempio -> unica vetrina che può citarlo
        release_ids = set()
        for path in build.private_release_files():
            rel_data = json.loads(path.read_text())
            release_ids.add(rel_data["id"])
            picks = rel_data["picks"]
            names |= {p["name"] for p in picks}
            for p in picks:
                if p["id"] in VETRINA_SAMPLES:
                    samples[p["name"]] = VETRINA_SAMPLES[p["id"]]
        self.assertTrue(names)
        files = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.split()
        leaks = []
        for rel in files:
            try:
                text = (ROOT / rel).read_text(errors="ignore")
            except (IsADirectoryError, FileNotFoundError, UnicodeDecodeError):
                continue
            old = subprocess.run(["git", "show", f"{base}:{rel}"], cwd=ROOT, capture_output=True, text=True, errors="ignore").stdout
            for n in names:
                allowed = samples.get(n)
                if allowed and rel in allowed:
                    continue
                if text.count(n) > old.count(n):
                    leaks.append(f"{rel}: {n}")
        self.assertEqual(leaks, [])
        # Nessun dato grezzo delle uscite private nel repo.
        for rid in release_ids:
            self.assertFalse(any(rid in rel for rel in files), rid)

    def test_vetrina_shows_only_its_sample(self):
        # Ogni vetrina nomina, tra le scelte della sua uscita privata, solo la scheda d'esempio.
        if build.PRIVATE_DIR is None:
            self.skipTest("RADAR_PRIVATE_DIR non impostato")
        for path in build.private_release_files():
            rel_data = json.loads(path.read_text())
            picks = rel_data["picks"]
            sample_ids = [i for i in VETRINA_SAMPLES if any(p["id"] == i for p in picks)]
            if not sample_ids:
                continue
            for page_rel in VETRINA_SAMPLES[sample_ids[0]]:
                page = (ROOT / page_rel).read_text()
                for p in picks:
                    if p["id"] != sample_ids[0]:
                        self.assertNotIn(p["name"], page, f"{p['name']} nella vetrina {page_rel}")

    def test_english_vetrine_keep_public_scope(self):
        landing = (ROOT / "en" / "radar" / "index.html").read_text()
        releases = landing.split('id="releases"', 1)[1].split("</section>", 1)[0]
        self.assertNotIn("(in Italian)", releases)
        self.assertIn('href="/en/radar/uscita-03/"', releases)
        self.assertIn('href="/en/radar/uscita-02/"', releases)
        self.assertNotIn('href="/radar/uscita-', releases)
        sitemap = (ROOT / "sitemap.xml").read_text()
        pages = {
            "03": {
                "sample": "Alessandro Sassaro",
                "score": "83.9",
                "written": "13/12/2026",
                "numbers": "09/12/2026",
                "rounds": "15 rounds",
                "sources": (
                    "https://www.transfermarkt.it/alessandro-sassaro/leistungsdatendetails/spieler/1075876/saison/2026",
                    "https://www.castellanzese.com/la-castellanzese-espugna-modena-cittadella-ko-0-1/",
                    "https://comunicati.lnd.it/storage/comunicati/2026/2027/Interregionale/1796988128_Comunicazioni_alle_societ___variazioni_del_13_12_2026_classifica_emittenti_autorizzate.pdf",
                ),
            },
            "02": {
                "sample": "Mattia Valmori",
                "score": "86.2",
                "written": "11/11/2026",
                "numbers": "08/11/2026",
                "rounds": "11 rounds",
                "sources": (
                    "https://www.castellanzese.com/a-testa-alta-al-melani-bella-castellanzese-ma-la-pistoiese-fa-4-2/",
                    "https://www.varesenews.it/2026/10/la-castellanzese-vola-al-terzo-posto-2-0-alla-correggese-con-castelletto-e-chessa/2711791/",
                    "https://comunicati.lnd.it/storage/comunicati/2026/2027/Interregionale/1793964370_Comunicazioni_alle_societ___variazioni_dell_8_11_2026_convocazioni_classifica_emittenti_autorizzate.pdf",
                ),
            },
        }
        for n, expect in pages.items():
            rel = f"en/radar/uscita-{n}/index.html"
            page = (ROOT / rel).read_text()
            it = (ROOT / "radar" / f"uscita-{n}" / "index.html").read_text()
            url = f"https://www.matchanalysispro.online/en/radar/uscita-{n}/"
            it_url = f"https://www.matchanalysispro.online/radar/uscita-{n}/"
            self.assertIn('<html lang="en">', page)
            self.assertIn(f'<link rel="canonical" href="{url}">', page)
            self.assertIn(f'hreflang="it" href="{it_url}"', page)
            self.assertIn(f'hreflang="en" href="{url}"', page)
            self.assertIn('og:locale" content="en_GB"', page)
            self.assertIn(f'href="/radar/uscita-{n}/" lang="it" hreflang="it">IT</a>', page)
            self.assertIn('href="/en/radar/access/"', page)
            self.assertIn('href="/en/radar/#metodo"', page)
            self.assertNotIn('href="/radar/accesso/"', page)
            self.assertNotIn('href="/prezzi/"', page)
            self.assertNotIn('href="/prodotti/"', page)
            self.assertNotIn("(in Italian)", page)
            self.assertIn(expect["sample"], page)
            self.assertIn(expect["score"], page)
            self.assertIn(expect["written"], page)
            self.assertIn(expect["numbers"], page)
            self.assertIn(expect["rounds"], page)
            for source in expect["sources"]:
                self.assertIn(source, page)
                self.assertIn(source, it)
            self.assertIn(f'href="/en/radar/uscita-{n}/" lang="en" hreflang="en">EN</a>', it)
            self.assertIn(f'hreflang="en" href="{url}"', it)
            self.assertIn(url, sitemap)
            self.assertIn(it_url, sitemap)
            body = page.split("<body>", 1)[1].lower()
            for banned in ("agente", "agenti", " bot", "ai agent", "slop"):
                self.assertNotIn(banned, body, banned)


if __name__ == "__main__":
    unittest.main()
