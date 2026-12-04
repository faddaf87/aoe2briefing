"""Prüft die App mit echten Daten (Stand aus tests/get_real.py).
Aufruf: python tests/real_test.py <app-ordner> <echte-daten-ordner> <ausgabe-ordner>"""
import json, os, re, sys, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

APP, REAL, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=APP)
Handler.log_message = lambda *a: None
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(("127.0.0.1", 0), Handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/index.html"

results, errors = [], []
def check(name, cond, info=""):
    results.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info and not cond else ""))

def serve(route):
    p = os.path.join(REAL, route.request.url.split("/data/", 1)[1])
    if os.path.exists(p): route.fulfill(path=p, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"})
    else: route.fulfill(status=404, body="nope")

# Wörter, die in Namen klein geschrieben stehen dürfen
SMALL = {"für", "der", "die", "das", "des", "den", "und", "bis", "damit", "alle", "von", "mit", "zu", "nicht", "nötig", "weißen", "berittener", "abgesessen",
         "and", "with", "it", "all", "of", "the", "to", "not", "needed", "line", "cavalry"}

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1600, "height": 1000})
    ctx.route("https://raw.githubusercontent.com/**", serve)
    ctx.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(URL)
    pg.click("#dstat"); pg.click("#d-update")
    pg.wait_for_function("document.querySelector('#d-msg').textContent.includes('Völker')", timeout=20000)
    pg.keyboard.press("Escape")
    data = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.data.v1'))")
    civs = data["civs"]
    check("Echte Daten: mindestens 50 Völker", len(civs) >= 50, len(civs))
    check("Datenformat v2", data.get("v") == 2)

    # A1/A2: keine kaputten Namen (alle Völker, beide Sprachen)
    bad = set()
    for c in civs.values():
        for lang in ("de", "en"):
            L = c[lang]
            names = [x["n"] for x in L["missing"] + L["rare"]] + [b["n"] for b in L["buildings"]] + [n for r in L["replaced"] for n in r["from"] + [r["to"]]]
            for n in names:
                for part in re.split(r"[(),;]", n):
                    for w in part.split():
                        if re.search(r"\w-[a-zäöüß]", w) and w not in ("Man-at-Arms", "Men-at-Arms"): bad.add(("Bindestrich", w))
                        if re.fullmatch(r"[a-zäöüß][\w’'-]*", w) and w not in SMALL: bad.add(("Wortteil", w, n))
                        if re.search(r"[A-Za-zÄÖÜäöüß]\.$", w): bad.add(("Kürzel", w, n))
    check("Namen: kein Bindestrich+Kleinbuchstabe, keine Wortteile, keine Kürzel", not bad, sorted(bad)[:12])
    de = {k: c["de"] for k, c in civs.items()}
    names = lambda k, f: [x["n"] for x in de[k][f]]
    allnames = {x for k in de for f in ("missing", "rare") for x in names(k, f)}
    for a, z in [("Goldberg bau", "Goldbergbau"), ("Ketten panzer", "Kettenpanzer"), ("Flügelhusar", "Geflügelter Husar")]:
        check(f"Name: {z} statt {a}", a not in allnames and any(z in x for x in allnames), z)
    check("Ein Name pro Einheit: kein Steppenreiter, kein Chevalier", not any(x in ("Steppenreiter", "Elite-Steppenreiter", "Chevalier") for x in allnames))

    # A3: Ersetzt statt Fehlt
    repl = lambda k: [(tuple(r["from"]), r["to"]) for r in de[k]["replaced"]]
    check("Polen: Mühle → Gutshof", (("Mühle",), "Gutshof") in repl("Poles") and "Mühle" not in names("Poles", "missing"), repl("Poles"))
    check("Kitan: Feld → Weide", (("Feld",), "Weide") in repl("Khitans") and "Feld" not in names("Khitans", "missing"), repl("Khitans"))
    check("Armenier: Kloster und Lager ersetzt", (("Kloster",), "Befestigte Kirche") in repl("Armenians") and (("Holzfällerlager", "Bergarbeiterlager"), "Maultierkarren") in repl("Armenians"), repl("Armenians"))
    check("Inka: Mühle und Lager → Siedlung", (("Mühle", "Holzfällerlager", "Bergarbeiterlager"), "Siedlung") in repl("Incas"), repl("Incas"))
    check("Georgier, Mapuche, Muisca, Tupi, Sizilianer, Hunnen: Ersetzt vorhanden", all(repl(k) for k in ("Georgians", "Mapuche", "Muisca", "Tupi", "Sicilians", "Huns")))
    check("Kein ersetztes Gebäude unter Fehlt", not any(n in names(k, "missing") for k in de for r in de[k]["replaced"] for n in r["from"]))
    # A5 Gebäude, A6 Zeitalter, A7 Bündel
    blds = {b["n"]: b["text"] for b in de["Poles"]["buildings"]}
    check("Polen: Gebäude Gutshof mit Hilfetext", "Gutshof" in blds and "Nahrung" in blds["Gutshof"] and "‹" not in blds["Gutshof"] and "Weiterentwicklungen" not in blds["Gutshof"], blds)
    check("Polen: Zeitalter an den Spezialtechnologien", "• Ritterzeit: Szlachta-Privilegien" in de["Poles"]["help"] and "• Imperialzeit: Lechisches Vermächtnis" in de["Poles"]["help"])
    check("Alle Völker: zwei Spezialtechnologien mit Zeitalter", all("• Ritterzeit: " in c["help"] and "• Imperialzeit: " in c["help"] for c in de.values()),
          [k for k, c in de.items() if "• Ritterzeit: " not in c["help"] or "• Imperialzeit: " not in c["help"]])
    inca = names("Incas", "missing")
    check("Inka: Stall gebündelt, Milizsoldat-Linie", inca[0].startswith("Stall und damit alle Kavallerie (") and any(x.startswith("Milizsoldat-Linie (Milizsoldat bis") for x in inca), inca)
    check("Polen: Geflügelter Husar groß im Bonustext", "Geflügelter Husar" in de["Poles"]["help"])
    check("Inka: 15/20/25/30 % (Update 177723)", "15/20/25/30" in de["Incas"]["help"])
    check("Seekrieg markiert", any(x.get("sea") for k in de for x in de[k]["missing"]))
    check("Armenier: Befestigte Kirche statt Wehrkirche im Bonustext", "Die erste Befestigte Kirche" in de["Armenians"]["help"] and not any("Wehrkirche" in c["help"] for c in de.values()))
    check("Kein fehlendes Leerzeichen nach Komma in Bonustexten", not any(re.search(r",[^\W\d_]", c["help"]) for c in de.values()),
          [k for k, c in de.items() if re.search(r",[^\W\d_]", c["help"])])

    with open(os.path.join(OUT, "real_civs.json"), "w", encoding="utf-8") as f:
        json.dump({k: de[k] for k in ("Poles", "Mongols", "Portuguese", "Tatars", "Khitans", "Incas", "Armenians", "Burgundians", "Huns", "Sicilians")}, f, ensure_ascii=False, indent=1)

    # Beispielspiel aus Prompt v2 (4v4, African Clearing, Polen auf der Flanke)
    game = {"map": "African Clearing", "mode": "4v4", "pos": "flank", "own": ["Poles", "Mongols", "Portuguese", "Tatars"], "enemy": ["Khitans", "Incas", "Armenians", "Burgundians"]}
    pg.evaluate("g => localStorage.setItem('aoe2b.game.v1', JSON.stringify(g))", game)
    pg.reload(); pg.wait_for_timeout(300)
    prompt = pg.input_value("#prompt")
    # Nur die abgeleiteten Listen und Gebäude; die offiziellen Bonustexte bleiben unverändert (z. B. Armenier: Dromone)
    derived = [l for l in prompt.splitlines() if l.startswith(("- Fehlt", "- Seltenere"))]
    sea = sorted({n for k in game["own"] + game["enemy"] for f in ("missing", "rare", "buildings") for n in (x["n"] for x in de[k][f] if x.get("sea"))
                  if any(n in l for l in derived) or f"\n• {n}: " in prompt})
    check("Land-Map: keine Seekriegs-Einträge im Prompt", "Seekriegs-Einträge sind entfernt" in prompt and not sea, sea)
    check("Map-Zeile, geprüfte Karte, Nomad-Vorlage", "- Map: African Clearing (Land, Nomad-Start)" in prompt and "# MAP-KARTE: African Clearing (geprüft)" in prompt and "# START-VORLAGE: NOMAD (geprüft)" in prompt)
    with open(os.path.join(OUT, "prompt_real_4v4.txt"), "w", encoding="utf-8") as f: f.write(prompt)
    # Golden-File (Paket D): eingefrorener Prompt fürs Beispielspiel, Ladedatum neutralisiert. Neu schreiben mit --update-golden (nach Durchsicht).
    golden = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden", "prompt_v2_4v4.txt")
    got = re.sub(r"geladen am \d\d\.\d\d\.\d{4}", "geladen am <DATUM>", prompt)
    if "--update-golden" in sys.argv or not os.path.exists(golden):
        os.makedirs(os.path.dirname(golden), exist_ok=True)
        with open(golden, "w", encoding="utf-8", newline="\n") as f: f.write(got)
        print("Golden-File geschrieben:", golden)
    want = open(golden, encoding="utf-8").read().replace("\r\n", "\n")
    first = next((i for i, (a, z) in enumerate(zip(want.splitlines(), got.splitlines())) if a != z), None)
    check("Golden-File: Prompt fürs Beispielspiel unverändert", want == got,
          f"erste Abweichung in Zeile {first + 1}: {want.splitlines()[first]!r} → {got.splitlines()[first]!r}" if first is not None else "Länge weicht ab")
    b.close()
srv.shutdown()
print("\nErrors:", errors or "keine")
print(f"{sum(r[1] for r in results)}/{len(results)} bestanden")
