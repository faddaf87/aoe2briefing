"""Prüft die App mit echten Daten (Stand aus tests/get_real.py).
Aufruf: python tests/real_test.py <app-ordner> <echte-daten-ordner> <ausgabe-ordner>"""
import json, os, re, sys, difflib, threading, http.server, socketserver, functools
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

# Golden-Files (Paket D): eingefroren nach Durchsicht, neu schreiben mit --update-golden
GOLDEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden")
def golden(name, got, what):
    p = os.path.join(GOLDEN, name)
    if "--update-golden" in sys.argv or not os.path.exists(p):
        os.makedirs(GOLDEN, exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f: f.write(got)
        print("Golden-File geschrieben:", p)
    want = open(p, encoding="utf-8").read().replace("\r\n", "\n")
    first = next((i for i, (a, z) in enumerate(zip(want.splitlines(), got.splitlines())) if a != z), None)
    check(f"Golden-File {name}: {what}", want == got,
          f"erste Abweichung in Zeile {first + 1}: {want.splitlines()[first]!r} → {got.splitlines()[first]!r}" if first is not None else "Länge weicht ab")

def prompt_for(pg, game):
    pg.evaluate("g => localStorage.setItem('aoe2b.game.v1', JSON.stringify(g))", game)
    pg.reload(); pg.wait_for_timeout(300)
    return pg.input_value("#prompt")
neutral = lambda p: re.sub(r"geladen am \d\d\.\d\d\.\d{4}", "geladen am <DATUM>", p)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1600, "height": 1000})
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=URL.rsplit("/", 1)[0])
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
    check("Datenformat v4 (D18)", data.get("v") == 4)

    # A1/A2: keine kaputten Namen (alle Völker, beide Sprachen)
    bad = set()
    for c in civs.values():
        for lang in ("de", "en"):
            L = c[lang]
            names = [x["n"] for x in L["missing"] + L["rare"]] + [b["n"] for b in L["buildings"]] + [n for r in L["replaced"] for n in r["from"] + r.get("to", [])]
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

    # A3: Ersetzt statt Fehlt (Format v4: „to“ ist eine Liste, „none“ steht für „nichts tritt an die Stelle“)
    repl = lambda k: [(tuple(r["from"]), tuple(r["to"]) if "to" in r else r["none"]) for r in de[k]["replaced"]]
    check("Polen: Gutshof statt Mühle", (("Mühle",), ("Gutshof",)) in repl("Poles") and "Mühle" not in names("Poles", "missing"), repl("Poles"))
    check("Kitan: Weide statt Feld", (("Feld",), ("Weide",)) in repl("Khitans") and "Feld" not in names("Khitans", "missing"), repl("Khitans"))
    check("Armenier: Kloster und Lager ersetzt", (("Kloster",), ("Befestigte Kirche",)) in repl("Armenians") and (("Holzfällerlager", "Bergarbeiterlager"), ("Maultierkarren",)) in repl("Armenians"), repl("Armenians"))
    check("Inka: Siedlung statt Mühle und Lager", (("Mühle", "Holzfällerlager", "Bergarbeiterlager"), ("Siedlung",)) in repl("Incas"), repl("Incas"))
    check("Georgier, Mapuche, Muisca, Tupi, Sizilianer, Hunnen: Ersetzt vorhanden", all(repl(k) for k in ("Georgians", "Mapuche", "Muisca", "Tupi", "Sicilians", "Huns")))
    check("Kein ersetzter Eintrag unter Fehlt", not any(n in names(k, "missing") for k in de for r in de[k]["replaced"] for n in r["from"]))
    # N5: Einheiten-Linien, geprüft mit den Baumdateien von aoe2techtree (gleiches Gebäude, gleiches Zeitalter, genau die Völker ohne Standard-Linie)
    LINES5 = [(("Bengalis", "Dravidians", "Gurjaras", "Hindustanis"), ("Rammbock", "Sturmbock"), ("Gepanzerter Elefant", "Belagerungselefant")),
              (("Chinese", "Jurchens", "Khitans", "Koreans"), ("Mange", "Onager"), ("Raketenkarren", "Schwerer Raketenkarren")),
              (("Incas", "Mapuche", "Muisca", "Tupi"), ("Milizsoldat", "Schwertkämpfer", "Langschwertkämpfer", "Zweihandschwertkämpfer", "Elitekämpfer"),
               ("Champi-Späher", "Champi-Läufer", "Champi-Krieger", "Elite-Champi-Krieger")),
              (("Shu", "Wei", "Wu"), ("Ritter", "Kavalier"), ("Hei-Guang-Kavallerie", "Schwere Hei-Guang-Kavallerie")),
              (("Romans",), ("Zweihandschwertkämpfer", "Elitekämpfer"), ("Legionär",)),
              (("Shu",), ("Skorpion", "Schwerer Skorpion"), ("Kriegsstreitwagen",))]
    for ks, frm, to in LINES5:
        check(f"Ersetzt (N5): {', '.join(to)} statt {', '.join(frm)} bei {', '.join(ks)}, nicht unter Fehlt oder Seltener",
              all((frm, to) in repl(k) and not set(frm + to) & set(names(k, "missing") + names(k, "rare")) for k in ks), [(k, repl(k)) for k in ks])
    check("Ersetzt (N5): Elefanten nur bei den vier Völkern ohne Rammbock", sum(("Gepanzerter Elefant",) == r[1][:1] for k in de for r in repl(k)) == 4)
    check("Inka: keine Milizsoldat-Linie mehr unter Fehlt (N5)", not any(x.startswith("Milizsoldat-Linie") for k in de for x in names(k, "missing")))
    # A5 Gebäude, A6 Zeitalter, A7 Bündel
    blds = {b["n"]: b["text"] for b in de["Poles"]["buildings"]}
    check("Polen: Gebäude Gutshof mit Hilfetext", "Gutshof" in blds and "Nahrung" in blds["Gutshof"] and "‹" not in blds["Gutshof"] and "Weiterentwicklungen" not in blds["Gutshof"], blds)
    check("Polen: Zeitalter an den Spezialtechnologien", "• Ritterzeit: Szlachta-Privilegien" in de["Poles"]["help"] and "• Imperialzeit: Lechisches Vermächtnis" in de["Poles"]["help"])
    check("Alle Völker: zwei Spezialtechnologien mit Zeitalter", all("• Ritterzeit: " in c["help"] and "• Imperialzeit: " in c["help"] for c in de.values()),
          [k for k, c in de.items() if "• Ritterzeit: " not in c["help"] or "• Imperialzeit: " not in c["help"]])
    inca = names("Incas", "missing")
    check("Inka: Stall gebündelt", inca[0].startswith("Stall und damit alle Kavallerie ("), inca)
    check("Polen: Geflügelter Husar groß im Bonustext", "Geflügelter Husar" in de["Poles"]["help"])
    check("Inka: 15, 20, 25 und 30 % (Update 177723, vorlesbar R3)", "in der Dunklen, Feudal-, Ritter- und Imperialzeit 15, 20, 25 und 30 % weniger Nahrung" in de["Incas"]["help"], de["Incas"]["help"])
    # R3: deutsche Völker- und Gebäudetexte ohne Schrägstriche und Abkürzungen; R6: Gebäudetexte mit Schlusspunkt
    texts = [(k, c["help"]) for k, c in de.items()] + [(k, b["text"]) for k, c in de.items() for b in c["buildings"]]
    unspeak = [(k, m) for k, t in texts for m in re.findall(r".{0,25}(?:/|→|\bLP\b|\bgg\.).{0,25}", t)]
    check("Alle deutschen Völker- und Gebäudetexte ohne „/“, Pfeile, „LP“, „gg.“", not unspeak, unspeak[:8])
    check("Reihen mit „und“: Zeitalter, Zahlen, „+1 X und +1 Y“", "10, 15 und 20 Lebenspunkte in der Feudal-, Ritter- und Imperialzeit" in de["Poles"]["help"]
          and "+1 Nahkampf und +1 Durchschlagspanzerung" in de["Tatars"]["help"] and "in der Dunklen, Feudal-, Ritter- und Imperialzeit" in de["Byzantines"]["help"]
          and "Kavallerie +4 Angriffsstärke gegen Fernkampfsoldat" in de["Burmese"]["help"], (de["Poles"]["help"], de["Byzantines"]["help"]))
    check("Gebäudetexte enden mit Satzzeichen (R6)", all(re.search(r"[.!?]$", b["text"]) for c in de.values() for b in c["buildings"]),
          [(k, b["n"]) for k, c in de.items() for b in c["buildings"] if not re.search(r"[.!?]$", b["text"])])
    check("Hunnen: Haus nicht nötig, als „none“ markiert", {"from": ["Haus"], "none": "nicht nötig"} in de["Huns"]["replaced"], de["Huns"]["replaced"])
    # N8: Vorzeichen vor Prozentwerten und Rohstoffmengen in Worten, kein Minus vor Ziffern mehr; übrige Pluszeichen bleiben
    SIGNED = r"[+\-–−][^\S\n]?\d+(?:, \d+)*(?: und \d+)?[^\S\n]?%|[+\-–−][^\S\n]?\d+\s(?:Einheiten )?(?:Holz|Nahrung|Gold|Steine?)\b|(?<![\w])[\-–−][^\S\n]?\d"
    signed = [(k, m) for k, t in texts for m in re.findall(r".{0,25}(?:" + SIGNED + r").{0,25}", t)]
    check("Alle deutschen Völker- und Gebäudetexte ohne Vorzeichen vor Prozentwerten und Rohstoffmengen, ohne Minus vor Ziffern (N8)", not signed, signed[:8])
    for k, s in [("Bengalis", "Elefanteneinheiten erleiden 25 % weniger Bonusschaden"), ("Bengalis", "neben Gold auch 10 % Nahrung"),
                 ("Chinese", "aber 50 Holz und 200 Nahrung weniger"), ("Poles", "Ritter kosten 60 % weniger Gold"), ("Mongols", "Jäger arbeiten um 40 % schneller"),
                 ("Tatars", "verursachen um 25 % mehr Schaden"), ("Armenians", "steigen um 40 %\n"), ("Dravidians", "kosten 50 % weniger\n"),
                 ("Persians", "mit 50 Einheiten Holz und 50 Einheiten Nahrung mehr"), ("Tupi", "Beginnt mit 25 mehr von jedem Rohstoff"),
                 ("Ethiopians", "erleiden 3 Schaden weniger von berittenen Einheiten"), ("Tatars", "+1 Nahkampf und +1 Durchschlagspanzerung")]:
        check(f"Vorzeichen in Worten (N8), {k}: „{s.strip()}“", s in de[k]["help"] + "\n", de[k]["help"])
    # Liste der geänderten Zeilen zum Durchsehen (N8): Zeile aus strings.json, daneben die Zeile der App (ähnlichste Zeile desselben Volkes)
    raw = json.load(open(os.path.join(REAL, "locales", "de", "strings.json"), encoding="utf-8"))
    src = json.load(open(os.path.join(REAL, "data.json"), encoding="utf-8"))["civs"]
    review = ["# Vorzeichen in Worten (plan.md N8): geänderte Zeilen der deutschen Völkertexte, Stand von tests/get_real.py.",
              "# Je Zeile: vorher (strings.json, nur Tags entfernt), jetzt (Prompt). Neu schreiben: real_test.py --update-golden", ""]
    for k in sorted(de, key=lambda k: de[k]["name"].translate(str.maketrans("ÄÖÜäöü", "AOUaou"))):
        t = re.sub(r"<[^>]+>", "", re.sub(r"/[ \t]*(?:<br\s*/?>)?\s*\n[ \t]*", "/", re.sub(r"<br\s*/?>[ \t]*\n?", "\n", raw[str(src[k]["help_string_id"])].replace("\\n", "\n"))))
        lines = [l.strip().replace(chr(0xa0), " ") for l in t.split("\n") if re.search(SIGNED, l)]
        if not lines: continue
        review.append(de[k]["name"])
        for l in lines:
            now = max(de[k]["help"].split("\n"), key=lambda x: difflib.SequenceMatcher(None, l, x).ratio())
            review += [f"  vorher: {l}", f"  jetzt:  {now.strip()}"]
    golden("vorzeichen_de.txt", "\n".join(review) + "\n", "Liste der Vorzeichen-Zeilen unverändert (N8)")
    check("Seekrieg markiert", any(x.get("sea") for k in de for x in de[k]["missing"]))
    check("Armenier: Befestigte Kirche statt Wehrkirche im Bonustext", "Die erste Befestigte Kirche" in de["Armenians"]["help"] and not any("Wehrkirche" in c["help"] for c in de.values()))
    check("Kein fehlendes Leerzeichen nach Komma in Bonustexten", not any(re.search(r",[^\W\d_]", c["help"]) for c in de.values()),
          [k for k, c in de.items() if re.search(r",[^\W\d_]", c["help"])])

    with open(os.path.join(OUT, "real_civs.json"), "w", encoding="utf-8") as f:
        json.dump({k: de[k] for k in ("Poles", "Mongols", "Portuguese", "Tatars", "Khitans", "Incas", "Armenians", "Burgundians", "Huns", "Sicilians")}, f, ensure_ascii=False, indent=1)

    # Beispielspiel aus Prompt v2 (4v4, African Clearing, Polen auf der Flanke)
    game = {"map": "African Clearing", "mode": "4v4", "pos": "flank", "own": ["Poles", "Mongols", "Portuguese", "Tatars"], "enemy": ["Khitans", "Incas", "Armenians", "Burgundians"]}
    prompt = prompt_for(pg, game)
    # Nur die abgeleiteten Listen und Gebäude; die offiziellen Bonustexte bleiben unverändert (z. B. Armenier: Dromone)
    derived = [l for l in prompt.splitlines() if l.startswith(("- Fehlt", "- Seltenere"))]
    sea = sorted({n for k in game["own"] + game["enemy"] for f in ("missing", "rare", "buildings") for n in (x["n"] for x in de[k][f] if x.get("sea"))
                  if any(n in l for l in derived) or f"\n• {n}: " in prompt})
    check("Land-Map: keine Seekriegs-Einträge im Prompt", "Seekriegs-Einträge sind entfernt" in prompt and not sea, sea)
    check("Map-Zeile, geprüfte Karte, Nomad-Vorlage", "- Map: African Clearing (Land, Nomad-Start)" in prompt and "# MAP-KARTE: African Clearing (geprüft)" in prompt and "# START-VORLAGE: NOMAD (geprüft)" in prompt)
    facts = prompt[prompt.index("# VÖLKER-FAKTEN"):prompt.index("# REGELN")]
    check("VÖLKER-FAKTEN vorlesbar: ohne „/“, Pfeile, „LP“ (R3)", not re.findall(r"/|→|->|\bLP\b", facts), re.findall(r".{0,25}(?:/|→|->|\bLP\b).{0,25}", facts)[:8])
    check("Ersetzt mit „statt“ (N5): „Gutshof statt Mühle“, Listen mit „und“", "- Ersetzt (kein Nachteil): Gutshof statt Mühle\n" in facts
          and "- Ersetzt (kein Nachteil): Siedlung statt Mühle, Holzfällerlager und Bergarbeiterlager; Champi-Späher, Champi-Läufer, Champi-Krieger und Elite-Champi-Krieger"
              " statt Milizsoldat, Schwertkämpfer, Langschwertkämpfer, Zweihandschwertkämpfer und Elitekämpfer\n" in facts
          and "- Seltenere Einheiten und Gebäude, die dieses Volk hat: " in facts and not any(" durch " in l for l in re.findall(r"- Ersetzt.*", facts)),
          re.findall(r"- Ersetzt.*", facts))
    check("VÖLKER-FAKTEN ohne Vorzeichen vor Prozentwerten und Rohstoffmengen (N8)", not re.findall(SIGNED, facts), re.findall(r".{0,25}(?:" + SIGNED + r").{0,25}", facts)[:8])
    check("Regel 5: Konter nur mit vorhandenen Einheiten (N4)", "Konter nur mit Einheiten und Technologien, die das jeweilige Volk laut VÖLKER-FAKTEN hat" in prompt)
    check("Regel 10: jeder Abschnitt für sich (N7)", "Jeder Abschnitt ist für sich verständlich" in prompt)
    check("Regel 12: „mehr“ und „weniger“ statt Vorzeichen (N8)", "keine Plus- und Minuszeichen, sondern „mehr“ und „weniger“" in prompt)
    check("4v4: Kombis 2 bis 4 Stichpunkte (N6)", prompt.count("2 bis 4") >= 2 and "1 bis 3 Stichpunkte" not in prompt)
    # Hunnen spielen im Beispiel nicht mit: Zeile einzeln bauen
    check("Hunnen: „Haus nicht nötig“", "- Ersetzt (kein Nachteil): Haus nicht nötig\n" in prompt_for(pg, dict(game, enemy=["Huns", "Incas", "Armenians", "Burgundians"])))
    with open(os.path.join(OUT, "prompt_real_4v4.txt"), "w", encoding="utf-8") as f: f.write(prompt)
    golden("prompt_v2_4v4.txt", neutral(prompt), "Prompt fürs Beispielspiel unverändert")

    # Beispielspiel des Nachtrags zum Prompt (plan.md N2, N5, N6): 2v2 Arena, Map ohne Karte mit Startmauern
    game2 = {"map": "Arena", "mode": "2v2", "own": ["Turks", "Burmese"], "enemy": ["Bohemians", "Bengalis"]}
    p2 = prompt_for(pg, game2)
    check("2v2 Arena: Map-Zeile mit Startmauern, keine Karte (N2)", "- Map: Arena (Land, Startmauern: Steinwall ohne Tor)\n" in p2
          and "# MAP-KARTE\nKeine geprüfte Map-Karte vorhanden.\n" in p2 and "# MAP-KARTE:" not in p2 and "Konkrete Angaben aus der MAP-KARTE" not in p2, p2[:600])
    check("2v2 Arena: MAP nur mit der Map-Zeile (N2)", "Gibt es keine MAP-KARTE, nenne nur die Angaben der Map-Zeile und sage sonst nichts über die Map." in p2
          and "Zuerst genau ein Stichpunkt mit den Angaben der Map-Zeile in SPIEL." in p2 and "Zuerst höchstens 4 Stichpunkte" not in p2)
    check("2v2 Arena: Kombis 1 bis 3 Stichpunkte (N6)", p2.count("1 bis 3 Stichpunkte") == 2, re.findall(r".{0,40}bis \d Stichpunkte.{0,20}", p2))
    check("2v2 Arena: Bengalen mit Elefanten statt Rammbock (N5)", "- Ersetzt (kein Nachteil): Gepanzerter Elefant und Belagerungselefant statt Rammbock und Sturmbock\n" in p2,
          re.findall(r"- Ersetzt.*", p2))
    with open(os.path.join(OUT, "prompt_real_2v2_arena.txt"), "w", encoding="utf-8") as f: f.write(p2)
    golden("prompt_2v2_arena.txt", neutral(p2), "Prompt fürs Beispielspiel des Nachtrags unverändert")

    # Frage zur Lage (plan.md U21): Beispielspiel 4v4 mit der Beispielantwort als Briefing und einer früheren Frage; ohne Schlüssel landet der Prompt in der Zwischenablage
    answer = open(os.path.join(GOLDEN, "antwort_4v4.md"), encoding="utf-8").read().replace("\r\n", "\n")
    pg.evaluate("""([g, a]) => { localStorage.setItem('aoe2b.game.v1', JSON.stringify(g)); localStorage.setItem('aoe2b.answer.v1', JSON.stringify(a));
      localStorage.setItem('aoe2b.asks.v1', JSON.stringify([{q: 'Der Kitan baut früh Türme an meinem Gold.', a: '- Dorfbewohner vom Gold abziehen, Holz sammeln.\\n- Rammen bauen, Türme einreißen.'}])); }""", [game, answer])
    pg.reload(); pg.wait_for_timeout(300)
    pg.fill("#q", "Gegner kommt mit Elefanten, was jetzt?"); pg.keyboard.press("Enter"); pg.wait_for_timeout(300)
    fq = pg.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
    check("Frage: Spieldaten ohne Start-Vorlage, Briefing, Regeln, Antwortformat, bisherige Frage, Frage zuletzt",
          "# VÖLKER-FAKTEN" in fq and "# START-VORLAGE" not in fq and "# AUSGABEFORMAT" not in fq and "# BRIEFING (habe ich zu Spielbeginn gehört)\n" + answer.strip() + "\n\n# REGELN" in fq
          and "\n\n# BISHERIGE FRAGEN IN DIESEM SPIEL\nFrage: Der Kitan baut früh Türme an meinem Gold.\nAntwort:\n- Dorfbewohner" in fq and fq.endswith("\n\n# FRAGE\nGegner kommt mit Elefanten, was jetzt?"), fq[-400:])
    check("Frage: dieselben Völker-Fakten wie im Briefing", fq[fq.index("# VÖLKER-FAKTEN"):fq.index("# BRIEFING")].strip() == prompt[prompt.index("# VÖLKER-FAKTEN"):prompt.index("# REGELN")].strip())
    with open(os.path.join(OUT, "prompt_real_frage_4v4.txt"), "w", encoding="utf-8") as f: f.write(fq)
    golden("prompt_frage_4v4.txt", neutral(fq), "Frage-Prompt fürs Beispielspiel unverändert")
    b.close()
srv.shutdown()
print("\nErrors:", errors or "keine")
print(f"{sum(r[1] for r in results)}/{len(results)} bestanden")
