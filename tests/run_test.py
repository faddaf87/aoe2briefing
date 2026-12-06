import json, os, re, sys, time, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

APP = sys.argv[1]       # Ordner mit index.html
FIX = sys.argv[2]       # Fixture-Ordner
SHOTS = sys.argv[3]
os.makedirs(SHOTS, exist_ok=True)

Handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=APP)
class Q(socketserver.TCPServer):
    allow_reuse_address = True
srv = Q(("127.0.0.1", 0), Handler)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{port}/index.html"

errors, results = [], []
def check(name, cond, info=""):
    results.append((name, bool(cond), info))
    print(("PASS " if cond else "FAIL ") + name + (f"  [{info}]" if info and not cond else ""))

def serve_fixture(route):
    u = route.request.url
    rel = u.split("/data/", 1)[1]
    p = os.path.join(FIX, rel)
    if os.path.exists(p):
        route.fulfill(path=p, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"})
    else:
        route.fulfill(status=404, body="nope")

with sync_playwright() as pw:
    b = pw.chromium.launch()
    ctx = b.new_context(viewport={"width": 1600, "height": 1000}, color_scheme="dark")
    ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=f"http://127.0.0.1:{port}")
    ctx.route("https://raw.githubusercontent.com/**", serve_fixture)
    ctx.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    ctx.route("https://fonts.gstatic.com/**", lambda r: r.abort())
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    pg.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" and "fonts" not in m.text and "ERR_FAILED" not in m.text else None)
    pg.goto(URL)
    pg.wait_for_timeout(300)
    check("Status ohne Daten", "Keine Völkerdaten" in pg.inner_text("#dstat"))
    check("Banner sichtbar", pg.is_visible("#nodata"))
    pg.screenshot(path=f"{SHOTS}/0_leer.png")

    # Daten laden
    pg.click("#dstat")
    pg.click("#d-update")
    pg.wait_for_function("document.querySelector('#d-msg').textContent.includes('Völker')", timeout=5000)
    msg = pg.inner_text("#d-msg")
    check("Daten geladen (12 Völker, Antike gefiltert)", "12 Völker" in msg, msg)
    pg.screenshot(path=f"{SHOTS}/1_daten.png")
    pg.keyboard.press("Escape")
    check("Status grün", "ok" in pg.get_attribute("#dstat", "class") and "heute" in pg.inner_text("#dstat"))

    stored = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.data.v1'))")
    N = lambda civ, f: [x["n"] for x in stored["civs"][civ]["de"][f]]
    az = stored["civs"]["Aztecs"]["de"]
    check("Azteken: fehlender Stall bündelt Husar, Ritter, Blutlinien", N("Aztecs", "missing")[0] == "Stall und damit alle Kavallerie (Husar, Ritter, Blutlinien)", N("Aztecs", "missing"))
    check("Azteken: Galeone als Seekrieg markiert", {"n": "Galeone", "sea": 1} in az["missing"], az["missing"])
    check("Azteken: Adlerkundschafter selten", "Adlerkundschafter" in N("Aztecs", "rare"), az["rare"])
    check("Hilfetext bereinigt", "<b>" not in az["help"] and "Teambonus:" in az["help"] and "• Dorfbewohner" in az["help"], az["help"][:200])
    check("Spezialtechnologien mit Zeitalter", "• Ritterzeit: Tech A (+1 Reichweite)\n• Imperialzeit: Tech B (+2 Rüstung)" in az["help"], az["help"])
    mo = N("Mongols", "missing")
    check("Mongolen: Armschutz fehlt", "Armschutz" in mo, mo)
    check("Namen: Goldbergbau zusammengefügt, Kürzel aufgelöst", "Goldbergbau" in mo and "Kettenhemd für Bogenschützen" in mo, mo)
    check("Name mit Umbruch bereinigt", "Elite-Steppenreiter" in N("Mongols", "rare") and "Langbogenschütze" not in mo, N("Mongols", "rare"))
    check("Datenformat v4 (D18)", stored.get("v") == 4, stored.get("v"))
    check("Völkertext vorlesbar: Reihen mit „und“, Umbruch nach „/“, LP ausgeschrieben (R3)",
          "• Gebäude 10, 20 und 30 % mehr Lebenspunkte in der Feudal-, Ritter- und Imperialzeit\n• Mönche +1 Nahkampf und +1 Durchschlagspanzerung" in az["help"]
          and "/" not in az["help"], az["help"])
    check("Völkertext: Vorzeichen in Worten, übrige Pluszeichen bleiben (N8)",
          all(s in az["help"] for s in ["• Kavallerie 20 % mehr TP\n", "• Ritter kosten 20 % weniger Gold\n", "• Elefanten erleiden 25 % weniger Bonusschaden\n",
                                        "• Start mit 50 Holz und 100 Nahrung weniger, aber 50 Gold mehr\n", "• Jäger arbeiten um 15 % schneller\n", "+1 Nahkampf"])
          and not re.search(r"[+\-–−]\s?\d+\s?%|(?<!\w)[\-–−]\d", az["help"]), az["help"])
    check("Englischer Völkertext bleibt unverändert", "Villagers work 10% faster" in stored["civs"]["Aztecs"]["en"]["help"])
    po = stored["civs"]["Poles"]["de"]
    check("Polen: Gutshof statt Mühle unter Ersetzt, nicht unter Fehlt", po["replaced"] == [{"from": ["Mühle"], "to": ["Gutshof"]}] and "Mühle" not in N("Poles", "missing"), po)
    sa = stored["civs"]["Saracens"]["de"]
    check("Sarazenen: Elefanten statt Rammbock-Linie unter Ersetzt, weder unter Fehlt noch unter Seltener (N5)",
          sa["replaced"] == [{"from": ["Rammbock", "Sturmbock"], "to": ["Gepanzerter Elefant", "Belagerungselefant"]}]
          and not {"Rammbock", "Sturmbock", "Gepanzerter Elefant", "Belagerungselefant"} & set(N("Saracens", "missing") + N("Saracens", "rare")), sa)
    check("Polen: Gebäude-Erklärung aus dem Hilfetext, Schlusspunkt ergänzt (R6)", po["buildings"] == [{"n": "Gutshof", "text": "Ersetzt die Mühle. Testtext."}], po["buildings"])
    check("Versteckte Einzel-Tech nicht gemeldet", not any("Versteckter" in x["n"] for c in stored["civs"].values() for x in c["de"]["missing"] + c["de"]["rare"]))
    check("Antike gefiltert", "Egyptians" not in stored["civs"])

    # Tastatur-Durchlauf 3v3: Modus → Map → Position (U20)
    rows = pg.eval_on_selector_all(".setup .row > label", "els => els.map(e => e.textContent)")
    check("Reihenfolge Modus, Map, Position (U20)", rows == ["Modus", "Map", "Meine Position"], rows)
    pg.click("#f-mode")
    pg.keyboard.type("3"); pg.keyboard.press("Tab")
    check("Positionsfeld sichtbar bei 3v3", pg.is_visible("#row-pos"))
    check("Nach dem Modus kommt die Map", pg.evaluate("document.activeElement.id") == "f-map", pg.evaluate("document.activeElement.id"))
    pg.keyboard.type("arab"); pg.keyboard.press("Tab")
    check("Nach der Map kommt die Position", pg.evaluate("document.activeElement.id") == "f-pos", pg.evaluate("document.activeElement.id"))
    pg.keyboard.type("poc"); pg.keyboard.press("Tab")
    for t in ["fran", "brit", "dän"]:
        pg.keyboard.type(t); pg.keyboard.press("Tab")
    for t in ["mong", "azt", "xyzneu"]:
        pg.keyboard.type(t); pg.keyboard.press("Tab")
    focused = pg.evaluate("document.activeElement.id")
    check("Fokus landet auf Kopieren", focused == "copy", focused)
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Spielstand korrekt", g["map"] == "Arabia" and g["mode"] == "3v3" and g["pos"] == "pocket"
          and g["own"] == ["Franks", "Britons", "Danes"] and g["enemy"] == ["Mongols", "Aztecs", "xyzneu"], g)
    labels = pg.eval_on_selector_all("#own label", "els => els.map(e => e.textContent)")
    check("Positionslabels Pocket", labels == ["Ich – Pocket (Mitte)", "Flanke", "Flanke"], labels)
    check("Flag ohne Daten bei Dänen", "ohne geprüfte Daten" in pg.inner_text("#fl-o2"))
    pg.keyboard.press("Control+Enter")
    pg.wait_for_timeout(200)
    prompt = pg.evaluate("navigator.clipboard.readText()")
    pv = pg.input_value("#prompt")  # Zwischenablage liefert unter Windows \r\n
    for s in ["Modus: 3v3", "Map: Arabia", "Meine Position: Pocket", "Ich – Pocket (Mitte): Franken (Franks)",
              "## Dänen (Danes) – KEINE GEPRÜFTEN DATEN", "## xyzneu – KEINE GEPRÜFTEN DATEN", "- Fehlt (haben die meisten Völker): ",
              "(Flanke oder Pocket)", "Keine geprüfte Map-Karte"]:
        check("Prompt enthält: " + s, s in prompt)
    check("Prompt verlangt Stichpunkte ohne Füllwörter und Wiederholungen", "10. Stil: Alle Abschnitte außer KERN bestehen nur aus Stichpunkten" in prompt and "Stichpunkte im Telegrammstil" in prompt
          and "Keine Quellenverweise" in prompt and "Keine Wiederholungen, auch nicht zwischen den Abschnitten" in prompt)
    check("Regel 10: jeder Abschnitt für sich verständlich (N7)", "   - Jeder Abschnitt ist für sich verständlich: keine Verweise wie „siehe oben“ oder „wie gesagt“, keine Pronomen, die sich auf andere Abschnitte beziehen. Namen dürfen sich wiederholen, Inhalte nicht.\n" in pv)
    check("Regel 5: Konter nur mit dem, was das Volk hat (N4)", "5. Allgemeines Spielwissen darfst du nutzen: Konter, Build-Order-Typen. Konter nur mit Einheiten und Technologien, die das jeweilige Volk laut VÖLKER-FAKTEN hat: nichts, was bei ihm unter „Fehlt“ steht.\n" in pv)
    check("Prompt fordert selbst keine Quelle und keine Absicherung an", "nenne die Quelle" not in prompt and "wahrscheinlich vorhat" not in prompt and "unsicher bist" not in prompt)
    check("Prompt: kein SPRECHTEXT, kein PLAN, kein ZEITPLAN (U16, Z1)", all(x not in prompt for x in ["SPRECHTEXT", "## PLAN", "ZEITPLAN", "MM:SS", "Zusammenfassung für"]))
    check("Prompt: ohne Tempo und Minuten (Z3)", not re.search(r"Tempo|Spieluhr|\d\s*Minute|Minute \d|typische Timings", prompt), re.findall(r".{0,30}(?:Tempo|Spieluhr|Minute \d|\d Minute).{0,30}", prompt))
    check("Prompt: alles außer KERN wird vorgelesen, Vorzeichen in Worten (N8)", "12. Alle Abschnitte außer KERN werden mir vorgelesen: keine Pfeile, keine Schrägstriche, keine Abkürzungen, keine Plus- und Minuszeichen, sondern „mehr“ und „weniger“." in prompt)
    check("Prompt: Kopf ohne Sortierung, Regeln 5, 7, 8, 9 und 11", "also knapp und konkret.\n\n# SPIEL" in pg.input_value("#prompt") and "nach Wichtigkeit" not in prompt
          and all(x in prompt for x in ["5. Allgemeines Spielwissen darfst du nutzen: Konter, Build-Order-Typen.",
                                        "Teamboni wirken für alle Spieler des jeweiligen Teams.", "7. Alles muss für mich machbar sein: genau ein Hauptplan (KERN, Zeile „Plan“), ein klarer Auslöser für einen Wechsel (GEGNER-ERWARTUNG)",
                                        "8. Keine Minuten- oder Uhrzeitangaben.", "9. Antworte auf Deutsch. Einheiten-, Gebäude- und Technamen", "11. Wenn ich später „Update: …“ schreibe"]))
    heads = re.findall(r"^## ([A-ZÄÖÜ -]+)$", pv[pv.index("# AUSGABEFORMAT"):], re.M)
    check("Prompt: Kapitel im Teamspiel (U16)", heads == ["KERN", "MAP", "MEIN VOLK", "VERBÜNDETE", "UNSERE KOMBI", "GEGNER", "GEGNER-KOMBI", "GEGNER-ERWARTUNG"], heads)
    check("Prompt ohne Map-Karte: MAP nur mit den Angaben der Map-Zeile, dann **Start:** und Erinnerung (N2)", "## MAP\nZuerst genau ein Stichpunkt mit den Angaben der Map-Zeile in SPIEL. Dann der Zwischentitel **Start:** mit genau einem Stichpunkt als Erinnerung: Das Dorfzentrum bildet ohne Pause Dorfbewohner aus" in pv
          and "höchstens 4 Stichpunkte" not in pv and "zum Beispiel wo das Dorfzentrum hinkommt" not in pv)
    check("Prompt: Kombis nur Zusammenspiel, Gegner mit Konter, Erwartung mit „Wenn …, dann …“", "keine Boni einzelner Völker wiederholen" in prompt and "Stärken, Schwächen, womit ich es kontere." in prompt
          and "Der letzte Stichpunkt hat die Form „Wenn …, dann …“" in prompt and "in welchem Zeitalter bringt" in prompt)
    check("3v3: Kombis mit 2 bis 4 Stichpunkten (N6)", "## UNSERE KOMBI\n2 bis 4 Stichpunkte: was unsere Völker" in pv and "## GEGNER-KOMBI\n2 bis 4 Stichpunkte: was ihre Völker" in pv)
    check("Ohne Antwort keine Vorlese-Karte", not pg.is_visible("#coach"))
    check("Azteken-Fakten im Prompt", "## Azteken (Aztecs)" in prompt and "Stall" in prompt)
    with open(f"{SHOTS}/prompt_3v3.txt", "w") as f: f.write(prompt)
    # Paket B: Map-Typ, Map-Karte, Seekriegs-Filter (A4)
    check("Map-Zeile mit Typ", "- Map: Arabia (Land)" in prompt, prompt[:400])
    check("Land-Map: Seekrieg entfernt", "Seekriegs-Einträge sind entfernt, weil die Map keinen Seekrieg hat." in prompt and "Galeone" not in prompt)
    check("Regel 3: Map-Fakten nur aus der MAP-KARTE und der Map-Zeile (N2)", "3. Map-Fakten nur aus der MAP-KARTE und der Map-Zeile in SPIEL. Gibt es keine MAP-KARTE, nenne nur die Angaben der Map-Zeile und sage sonst nichts über die Map." in prompt)
    pl = pg.input_value("#prompt")
    check("Land-Map ohne Nomad-Start und ohne Karte: keine Start-Vorlage, keine Build-Order, kein Verweis auf die Karte (S4, N2)", "# START-VORLAGE" not in pl and "Webstuhl" not in pl
          and "\n4. Für diese Map gibt es keine START-VORLAGE: Unter **Start:** im Abschnitt MAP steht nur die Erinnerung, keine Build-Order und keine allgemeinen Schritte.\n" in pl)
    def set_map(m):
        pg.fill("#f-map", m); pg.keyboard.press("Tab"); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(50)
        return pg.input_value("#prompt")
    pc = set_map("Coastal")
    check("Hybrid-Map: Seekrieg bleibt, keine Start-Vorlage", "- Map: Coastal (Hybrid)\n" in pc and "Galeone" in pc and "Seekriegs-Einträge" not in pc
          and "# START-VORLAGE" not in pc and "4. Für diese Map gibt es keine START-VORLAGE" in pc and "Spielminuten" not in pc)
    pa = set_map("african clearing")
    check("African Clearing: Typ, Nomad-Start, geprüfte Karte, Vorlage unter **Start:**",
          all(s in pa for s in ["- Map: African Clearing (Land, Nomad-Start)", "# MAP-KARTE: African Clearing (geprüft)\nFakten:\n- Nomad-Start:",
                                "\nBewährt:\n- Dorfzentrum sofort bauen", "Seekriegs-Einträge sind entfernt",
                                "4. Den Start unter **Start:** im Abschnitt MAP baust du aus der START-VORLAGE: dieselben Schritte in derselben Reihenfolge, je Schritt ein Stichpunkt. Konkrete Angaben aus der MAP-KARTE (Ort, Tiere) darfst du einsetzen.",
                                "## MAP\nZuerst höchstens 4 Stichpunkte: was die Map für genau dieses Spiel bedeutet und was daraus folgt, zum Beispiel wo das Dorfzentrum hinkommt. "
                                "Dann der Zwischentitel **Start:** mit den Schritten der START-VORLAGE und danach genau einem Stichpunkt als Erinnerung"]) and "Galeone" not in pa, pa[:1500])
    check("Nomad-Vorlage: nur die Schritte, die von der Map abhängen (S4)", "# START-VORLAGE: NOMAD (geprüft)\n1. Die Dorfbewohner finden" in pa
          and "\n4. Nutztiere zum Dorfzentrum holen und dabei erkunden. Wehrhafte Tiere nur mit mehreren Dorfbewohnern angreifen.\n\n# VÖLKER-FAKTEN" in pa
          and "ohne Pause Dorfbewohner ausbilden" not in pa)
    check("Karte und Vorlage mit den Wörtern des Spiels (R5)", all(s in pa for s in ["Küstenfischen", "Keine Beerensträucher", "Nutztiere: Schafe oder Ziegen", "Wehrhafte Tiere zum Locken wie Wildschweine"])
          and not re.search(r"Herdentier|Uferfisch|Beerenbüsch|Eber", pa))
    check("Map-Flag: Typ und geprüfte Karte", pg.inner_text("#mapflag") == "Land, Nomad-Start · geprüfte Map-Karte vorhanden", pg.inner_text("#mapflag"))
    pu = set_map("Meine Testmap")
    check("Unbekannte Map: Typ unbekannt, nur Rückfall", "- Map: Meine Testmap (Typ unbekannt)\n" in pu and "# MAP-KARTE\nKeine geprüfte Map-Karte vorhanden.\n" in pu
          and "Fakten:" not in pu and "Seekriegs-Einträge" not in pu and "Galeone" in pu and "# START-VORLAGE" not in pu)
    pb = set_map("Budapest")
    check("Budapest: Land ohne Start-Vorlage und ohne Startmauern", "- Map: Budapest (Land)\n" in pb and "# START-VORLAGE" not in pb and "Seekriegs-Einträge sind entfernt" in pb)
    pn = set_map("Nomad")
    check("Nomad ohne Karte: Typ unbekannt, Nomad-Vorlage, MAP mit Map-Zeile und Vorlage, kein Verweis auf die Karte (N2)", "- Map: Nomad (Typ unbekannt, Nomad-Start)" in pn and "# START-VORLAGE: NOMAD (geprüft)" in pn and "Galeone" in pn
          and "je Schritt ein Stichpunkt. Ändere einen Schritt nur" in pn and "Konkrete Angaben aus der MAP-KARTE" not in pn
          and "## MAP\nZuerst genau ein Stichpunkt mit den Angaben der Map-Zeile in SPIEL. Dann der Zwischentitel **Start:** mit den Schritten der START-VORLAGE und danach" in pn)
    pr = set_map("Arena")
    check("Arena: Startmauern mit Mauertyp in der Map-Zeile und im Map-Flag (N2)", "- Map: Arena (Land, Startmauern: Steinwall ohne Tor)\n" in pr
          and pg.inner_text("#mapflag").startswith("Land, Startmauern: Steinwall ohne Tor · keine Map-Karte"), pg.inner_text("#mapflag"))
    ph = set_map("Hill Fort")
    check("Hill Fort und Hideout: Palisaden als Startmauern (N2)", "- Map: Hill Fort (Typ unbekannt, Startmauern: Befestigter Palisadenwall ohne Tor)\n" in ph
          and "- Map: Hideout (Land, Startmauern: Palisadenwall ohne Tor)\n" in set_map("Hideout"))
    set_map("Arabia")

    # Mausauswahl + Moduswechsel 2v2
    pg.click("#f-mode"); pg.keyboard.type("2"); pg.keyboard.press("Enter")
    check("Positionsfeld weg bei 2v2", not pg.is_visible("#row-pos"))
    labels = pg.eval_on_selector_all("#own label", "els => els.map(e => e.textContent)")
    check("Labels 2v2", labels == ["Ich", "Partner"], labels)
    p2 = pg.input_value("#prompt")
    h2 = re.findall(r"^## ([A-ZÄÖÜ -]+)$", p2[p2.index("# AUSGABEFORMAT"):], re.M)
    check("2v2: keine Positionsangabe, Regel ohne Flanke, mit Teamboni und allen Team-Kapiteln", "Meine Position" not in p2 and "keine Flanke und keine Pocket" in p2
          and "Teamboni wirken für alle Spieler des jeweiligen Teams." in p2 and h2 == ["KERN", "MAP", "MEIN VOLK", "VERBÜNDETE", "UNSERE KOMBI", "GEGNER", "GEGNER-KOMBI", "GEGNER-ERWARTUNG"]
          and "meine Rolle im Team" in p2, h2)
    check("2v2: Kombis mit 1 bis 3 Stichpunkten (N6)", "## UNSERE KOMBI\n1 bis 3 Stichpunkte: was unsere Völker" in p2 and "## GEGNER-KOMBI\n1 bis 3 Stichpunkte: was ihre Völker" in p2 and "2 bis 4" not in p2)
    # Klickauswahl in Liste
    pg.click("#f-e1"); pg.keyboard.type("sar")
    pg.click("#c-e1 li[data-i='0']")
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Klick wählt Sarazenen", g["enemy"][1] == "Saracens", g["enemy"])
    ps = pg.input_value("#prompt")
    check("Prompt: Ersetzt als „Y statt X“, auch für Einheiten (N5)", "- Ersetzt (kein Nachteil): Gepanzerter Elefant und Belagerungselefant statt Rammbock und Sturmbock\n" in ps
          and "durch" not in ps[ps.index("## Sarazenen"):], ps[ps.index("## Sarazenen"):][:900])
    # Escape stellt alten Wert wieder her
    pg.click("#f-o0"); pg.keyboard.type("teu"); pg.keyboard.press("Escape"); pg.keyboard.press("Tab")
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Escape verwirft Eingabe", g["own"][0] == "Franks", g["own"])

    # Map-Karte anlegen
    pg.click("button[data-open='ov-cards']")
    check("Kartendialog übernimmt Map", pg.input_value("#k-map") == "Arabia", pg.input_value("#k-map"))
    pg.fill("#k-text", "Offene Map. Gold und Stein am Startort, Jagd: Hirsche und Wildschweine.")
    pg.click("#k-save")
    pg.keyboard.press("Escape")
    check("Map-Flag: Karte vorhanden", "vorhanden" in pg.inner_text("#mapflag"))
    check("Karte im Prompt", "Gold und Stein am Startort" in pg.input_value("#prompt"))
    # RMS-Datei
    rms = os.path.join(SHOTS, "Gold_Rush.rms")
    with open(rms, "w") as f: f.write("<PLAYER_SETUP>\nrandom_placement\n<OBJECTS_GENERATION>\ncreate_object GOLD { number_of_objects 7 }\n")
    pg.click("button[data-open='ov-cards']")
    pg.fill("#k-map", ""); pg.keyboard.press("Tab")
    pg.set_input_files("#k-rms", rms)
    pg.wait_for_timeout(150)
    check("RMS: Map-Name erraten", pg.input_value("#k-map") == "Gold Rush", pg.input_value("#k-map"))
    pg.click("#k-copy"); pg.wait_for_timeout(150)
    rp = pg.evaluate("navigator.clipboard.readText()")
    check("RMS-Prompt enthält Skript", "„Gold Rush“" in rp and "number_of_objects 7" in rp)
    pg.screenshot(path=f"{SHOTS}/2_karten.png")
    pg.keyboard.press("Escape")

    # Antwort einfügen (Beispiel): Briefing und Kapitel zum Vorlesen
    pg.click("#sample")
    pg.wait_for_timeout(200)
    core = pg.eval_on_selector_all("#core .ln b", "els => els.map(e => e.textContent)")
    check("KERN-Zeilen", core == ["Map", "Plan", "Achtung"], core)
    secs = pg.eval_on_selector_all("#secs > .sec h2", "els => els.map(e => e.textContent)")
    chaps = lambda p=pg: p.eval_on_selector_all("#tl button", "els => els.map(e => e.textContent)")
    TEAMCH = ["Map", "Mein Volk", "Verbündete", "Unsere Kombi", "Gegner", "Gegner-Kombi", "Gegner-Erwartung"]
    check("Beispiel: alle Abschnitte gerendert, Kapitel in dieser Reihenfolge (U16)", secs == TEAMCH and chaps() == TEAMCH, (secs, chaps()))
    check("Kein Sprechtext und keine Spieluhr mehr", pg.locator(".s-speech, details.sec, #clock, #c-start, #c-set, #tl-note").count() == 0)
    check("Beispiel: **Start:** bleibt im Abschnitt MAP", pg.eval_on_selector_all(".sec.s-map strong", "els => els.map(e => e.textContent)") == ["Start:"])
    check("Empty-State weg", not pg.is_visible("#empty"))
    pg.screenshot(path=f"{SHOTS}/3_briefing_desktop.png", full_page=True)

    # Echte Antwort mit Abweichungen im Format; Abschnitte aus älteren Antworten gelten als unbekannt (Z3, T5)
    weird = ("Klar, hier ist dein Briefing:\n\n**MAP**\n- Offen.\n\n### KERN\n- **Map:** offen\n- **Plan:** Bogen\n- **Achtung:** Rammen\n\n"
             "## GEGNER\n### Gegner 1: Mongolen\n- schnell\n\n## Gegner-Kombi\n- Raids\n\n## ZEITPLAN\n- 05:00 | eins\n\n## NOTIZEN\n- zwei\n")
    pg.fill("#answer", weird)
    pg.wait_for_timeout(150)
    core = pg.eval_on_selector_all("#core .ln b", "els => els.map(e => e.textContent)")
    check("Robust: fett/### Überschriften", core == ["Map", "Plan", "Achtung"], core)
    check("Robust: Gegner-Kombi nicht unter Gegner, unbekannte Abschnitte (auch ZEITPLAN) werden gezeigt und vorgelesen", chaps() == ["Map", "Gegner", "Gegner-Kombi", "ZEITPLAN", "NOTIZEN"], chaps())
    enemy_h4 = pg.eval_on_selector_all(".sec.s-enemy h4", "els => els.map(e => e.textContent)")
    check("Unterüberschrift 'Gegner 1: Mongolen' bleibt im Abschnitt", enemy_h4 == ["Gegner 1: Mongolen"], enemy_h4)

    pg.fill("#answer", weird[weird.index("### KERN"):])
    check("Ohne MAP: Vorlesen beginnt mit dem ersten vorhandenen Abschnitt", pg.is_visible("#coach") and chaps()[0] == "Gegner", chaps())
    pg.fill("#answer", "## SPRECHTEXT\nAlte Antwort.\n\n## KERN\nMap: a\nPlan: b\nAchtung: c\n\n## PLAN\n- alt")
    check("Alte Antwort: SPRECHTEXT und PLAN als unbekannte Abschnitte", chaps() == ["SPRECHTEXT", "PLAN"] and pg.locator(".sec.s-other").count() == 2, chaps())

    # Beispielantwort fürs Beispielspiel (4v4) besteht die Antwortprüfung und wird vollständig erkannt
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from check_answer import check_answer
    tl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "golden", "antwort_4v4.md"), encoding="utf-8").read()
    bad = [(n, i) for n, ok, i in check_answer(tl) if not ok]
    check("Antwortprüfung: Beispielantwort 4v4 besteht alle Regeln", not bad, bad)
    pg.fill("#answer", tl); pg.wait_for_timeout(150)
    core = pg.eval_on_selector_all("#core .ln b", "els => els.map(e => e.textContent)")
    check("Beispielantwort: KERN, alle Kapitel", core == ["Map", "Plan", "Achtung"] and chaps() == TEAMCH, (core, chaps()))
    h4 = pg.eval_on_selector_all(".sec.s-allies h4, .sec.s-enemy h4", "els => els.map(e => e.textContent)")
    check("Beispielantwort: Unterüberschriften je Volk", h4 == ["Mongolen", "Portugiesen", "Tataren", "Kitan", "Inka", "Armenier", "Burgunder"], h4)
    check("Beispielantwort: **Start:** bleibt im Abschnitt MAP", pg.eval_on_selector_all(".sec.s-map strong", "els => els.map(e => e.textContent)") == ["Start:"])
    check("Beispielantwort: Briefing ohne Rest vor der ersten Überschrift", pg.locator(".sec.s-pre, .sec.s-other").count() == 0)
    old = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "prompt-v2", "AoE2 Testlauf v2.md"), encoding="utf-8").read()
    oldbad = {n for n, ok, i in check_answer(old) if not ok}
    check("Antwortprüfung: Testlauf aus Prompt v2 fällt durch (Kapitel, Minuten)", {"Überschriften wie verlangt (Teamspiel oder 1v1)", "Keine Minuten- oder Uhrzeitangaben (Z3)"} <= oldbad, oldbad)
    from check_answer import check_ask
    good = "- Speerkämpfer an die Holzfäller stellen.\n- Plänkler dazu, Ritter meiden.\n"
    askbad = {n for n, ok, i in check_ask("## LAGE\n- Wahrscheinlich kommen Ritter in Minute 12 oder 13.\n- A/B\n- +2 Sicht\n- vier") if not ok}
    check("Antwortprüfung Frage (U21): gute Antwort besteht, schlechte fällt durch",
          all(ok for _, ok, _ in check_ask(good)) and {"1 bis 3 Stichpunkte, sonst nichts", "Keine Absicherungen oder Quellenverweise", "Keine Minuten- oder Uhrzeitangaben (Z3)",
                                                       "Ohne Pfeile und Schrägstriche", "Ohne Plus- und Minuszeichen vor Zahlen (N8)"} <= askbad, askbad)

    # 1v1: ohne Teamboni-Satz, Matchup statt der Kombis, keine Verbündeten
    pg.click("#f-mode"); pg.keyboard.type("1"); pg.keyboard.press("Enter")
    p1 = pg.input_value("#prompt")
    h1 = re.findall(r"^## ([A-ZÄÖÜ -]+)$", p1[p1.index("# AUSGABEFORMAT"):], re.M)
    check("1v1: Kapitel Map, Mein Volk, Gegner, Matchup, Gegner-Erwartung", h1 == ["KERN", "MAP", "MEIN VOLK", "GEGNER", "MATCHUP", "GEGNER-ERWARTUNG"], h1)
    check("1v1: Gegnervolk, kein Teamboni-Satz, keine Rolle im Team", "Für das Gegnervolk höchstens drei Stichpunkte" in p1 and "Teamboni wirken" not in p1
          and "womit ich spiele" in p1 and "Rolle im Team" not in p1 and "der Gegner in welchem Zeitalter" in p1 and "keine Flanke und keine Pocket" in p1)
    pg.click("#f-mode"); pg.keyboard.type("2"); pg.keyboard.press("Enter")

    # Neues Spiel
    pg.click("#sample")
    pg.keyboard.press("Alt+n")
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Neues Spiel leert", g["map"] == "" and all(v == "" for v in g["own"] + g["enemy"]) and g["mode"] == "2v2", g)
    check("Fokus auf Map", pg.evaluate("document.activeElement.id") == "f-map")

    # Auswahlliste (U19): der markierte Eintrag der offenen Liste gewinnt, auch im leeren Feld
    G = lambda: pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    lab = lambda sel: pg.eval_on_selector(sel, "el => el.firstChild.textContent")
    active = lambda: pg.evaluate("document.activeElement.id")
    pg.evaluate("document.activeElement.blur()")
    pg.click("#f-map")
    check("Leere Map per Klick: Liste offen, nichts markiert", pg.is_visible("#c-map ul") and pg.locator("#c-map li.hi").count() == 0)
    pg.keyboard.press("Tab")
    check("Ohne Markierung übernimmt Tab nichts", G()["map"] == "" and pg.input_value("#f-map") == "", G()["map"])
    pg.click("#f-map"); want = lab("#c-map li[data-i='3']")
    pg.click("#c-map li[data-i='3']")
    check("Leere Map: Klick in die Liste wählt die Map", G()["map"] == want and pg.input_value("#f-map") == want, (G()["map"], want))
    check("Nach dem Klick weiter zum ersten Volk", active() == "f-o0", active())
    pg.keyboard.press("ArrowDown"); first = pg.eval_on_selector("#c-o0 li.hi", "el => el.dataset.i")
    pg.keyboard.press("ArrowDown"); want = lab("#c-o0 li.hi")
    pg.keyboard.press("Tab")
    check("Leeres Volk: Pfeil runter beginnt beim ersten Eintrag, Tab übernimmt den markierten", first == "0" and pg.input_value("#f-o0") == want and G()["own"][0] != "", (first, want, pg.input_value("#f-o0")))
    pg.evaluate("document.activeElement.blur()")
    pg.click("#f-o1"); want = lab("#c-o1 li[data-i='2']")
    pg.click("#c-o1 li[data-i='2']")
    check("Leeres Volk: Klick in die Liste wählt das Volk", pg.input_value("#f-o1") == want and G()["own"][1] != "", (want, pg.input_value("#f-o1")))
    pg.click("#f-map"); pg.keyboard.press("ArrowDown"); want = lab("#c-map li.hi")
    pg.keyboard.press("Tab")
    check("Offene Liste: Tab übernimmt den markierten Eintrag", G()["map"] == want and want == lab("#c-map li[data-i='4']"), (G()["map"], want))
    bg = lambda sel: pg.eval_on_selector(sel, "el => getComputedStyle(el).backgroundColor")
    pg.click("#f-map"); blue = bg("#c-map li.hi")
    pg.hover("#c-map li[data-i='6']")
    check("Maus färbt den Eintrag darunter hell (U19)", bg("#c-map li[data-i='6']") not in (bg("#c-map li[data-i='7']"), blue), (bg("#c-map li[data-i='6']"), blue))
    pg.hover("#c-map li.hi")
    check("Markierung bleibt unter der Maus blau", bg("#c-map li.hi") == blue, bg("#c-map li.hi"))
    pg.evaluate("document.activeElement.blur()")
    check("Darüberfahren wählt nichts", G()["map"] == want, G()["map"])
    pg.click("#f-map"); pg.keyboard.press("Backspace"); pg.keyboard.press("Tab")
    check("Map-Text gelöscht: Tab leert die Map", G()["map"] == "" and pg.input_value("#f-map") == "", G()["map"])
    pg.click("#f-mode"); pg.keyboard.press("Backspace"); pg.keyboard.press("Tab")
    check("Modus-Text gelöscht: Pflichtfeld bleibt", G()["mode"] == "2v2" and pg.input_value("#f-mode") == "2v2", G()["mode"])

    # Persistenz nach Reload
    pg.reload(); pg.wait_for_timeout(300)
    check("Nach Reload: Daten + Karten da", "heute" in pg.inner_text("#dstat") and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('aoe2b.cards.v1'))).length") == 1)

    # Z3: Tempo entfallen – keine Felder, gespeicherte Werte werden ignoriert und beim nächsten Speichern verworfen
    pg.evaluate("() => { const s = JSON.parse(localStorage.getItem('aoe2b.settings.v1') || '{}'); s.feudal = 14; s.castle = 22; localStorage.setItem('aoe2b.settings.v1', JSON.stringify(s)); }")
    pg.reload(); pg.wait_for_timeout(300)
    pg.click("button[data-open='ov-set']")
    check("Tempo: keine Felder mehr in den Einstellungen", pg.locator("#s-feudal, #s-castle").count() == 0)
    pg.select_option("#s-lang", "de"); pg.keyboard.press("Escape")
    s = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.settings.v1'))")
    check("Tempo: alter Wert nicht im Prompt und nicht mehr gespeichert", "Tempo" not in pg.input_value("#prompt") and "feudal" not in s and "castle" not in s, s)

    # Englisch
    pg.click("button[data-open='ov-set']"); pg.select_option("#s-lang", "en"); pg.keyboard.press("Escape")
    pg.click("#f-o0"); pg.keyboard.type("bri"); pg.keyboard.press("Tab")
    check("Englische Namen", pg.input_value("#f-o0") == "Britons" and "## Britons" in pg.input_value("#prompt"))
    pg.click("button[data-open='ov-set']"); pg.select_option("#s-lang", "de"); pg.keyboard.press("Escape")

    # Völkersuche findet deutsche und englische Namen, egal welche Sprache eingestellt ist (plan.md U10)
    for lang in ["de", "en"]:
        pg.click("button[data-open='ov-set']"); pg.select_option("#s-lang", lang); pg.keyboard.press("Escape")
        for q in ["c", "k"]:
            pg.click("#f-e1"); pg.keyboard.type(q)
            hits = pg.eval_on_selector_all("#c-e1 li", "els => els.map(e => e.textContent)")
            check(f"Sprache {lang}: '{q}' findet Kumanen/Cumans", any("Kumanen" in h or "Cumans" in h for h in hits), hits)
            pg.keyboard.press("Escape")
    pg.click("button[data-open='ov-set']"); pg.select_option("#s-lang", "de"); pg.keyboard.press("Escape")

    # Fallback manuell: Abruf blockiert
    ctx.unroute("https://raw.githubusercontent.com/**")
    ctx.route("https://raw.githubusercontent.com/**", lambda r: r.abort())
    ctx.route("https://aoe2techtree.net/**", lambda r: r.abort())
    pg.click("#dstat"); pg.click("#d-update")
    pg.wait_for_function("document.querySelector('#d-msg').classList.contains('err')", timeout=5000)
    check("Fehler zeigt manuellen Weg", pg.evaluate("document.querySelector('#d-manual').open"))
    pg.set_input_files("#d-files", [os.path.join(FIX, "data.json"), os.path.join(FIX, "locales/de/strings.json"), os.path.join(FIX, "locales/en/strings.json")])
    pg.wait_for_function("document.querySelector('#d-msg').textContent.includes('Völker')", timeout=5000)
    m = pg.inner_text("#d-msg")
    check("Manuell geladen, Sprachen erkannt", "Keine inhaltlichen Änderungen" in m and "de, en" in pg.inner_text("#d-info"), m)
    pg.keyboard.press("Escape")

    # Altersanzeige
    pg.evaluate("""() => { const d = JSON.parse(localStorage.getItem('aoe2b.data.v1')); d.fetchedAt = new Date(Date.now() - 10*86400000).toISOString(); localStorage.setItem('aoe2b.data.v1', JSON.stringify(d)); }""")
    pg.reload(); pg.wait_for_timeout(200)
    check("Gelb ab >7 Tagen", "warn" in pg.get_attribute("#dstat", "class") and "vor 10 Tagen" in pg.inner_text("#dstat"))
    pg.evaluate("""() => { const d = JSON.parse(localStorage.getItem('aoe2b.data.v1')); d.fetchedAt = new Date(Date.now() - 30*86400000).toISOString(); localStorage.setItem('aoe2b.data.v1', JSON.stringify(d)); }""")
    pg.reload(); pg.wait_for_timeout(200)
    check("Rot ab >21 Tagen", "bad" in pg.get_attribute("#dstat", "class"))

    # Mobil + hell
    m = b.new_context(viewport={"width": 390, "height": 844}, color_scheme="light", device_scale_factor=2)
    m.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    mp = m.new_page()
    mp.on("pageerror", lambda e: errors.append("mobile pageerror: " + str(e)))
    mp.goto(URL); mp.wait_for_timeout(200)
    mp.click("#sample"); mp.wait_for_timeout(150)
    sw = mp.evaluate("document.documentElement.scrollWidth")
    check("Mobil: kein horizontales Scrollen", sw <= 390, sw)
    mp.screenshot(path=f"{SHOTS}/4_mobil.png", full_page=True)

    # Sprachausgabe mit nachgebauter Speech-API (plan.md T9)
    v = b.new_context(viewport={"width": 1600, "height": 1000})
    v.grant_permissions(["clipboard-read", "clipboard-write"], origin=f"http://127.0.0.1:{port}")
    v.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    v.add_init_script(SPEECH_MOCK := """(() => {
      const HEDDA = {name: 'Microsoft Hedda', lang: 'de-DE', localService: true}, NAT = {name: 'Microsoft Katja Online (Natural)', lang: 'de-DE', localService: false};
      window.__log = []; window.__ms = 20; window.__fail = false; window.__voices = [HEDDA];
      window.__natural = on => { window.__voices = on ? [HEDDA, NAT] : [HEDDA]; synth.dispatchEvent(new Event('voiceschanged')); };
      class Synth extends EventTarget {
        q = []; timer = 0;
        get speaking() { return this.q.length > 0; } get pending() { return this.q.length > 1; }
        getVoices() { return window.__voices; }
        speak(u) { this.q.push(u); if (!this.timer) this.next(); }
        next() { const u = this.q[0]; if (!u) { this.timer = 0; return; }
          this.timer = setTimeout(() => { this.q.shift();
            if (window.__fail && u.voice && !u.voice.localService) u.onerror({error: 'network'});
            else { window.__log.push({text: u.text, voice: u.voice && u.voice.name, t: performance.now()}); u.onend({}); }
            this.next(); }, window.__ms); }
        cancel() { const q = this.q; this.q = []; clearTimeout(this.timer); this.timer = 0; q.forEach(u => u.onerror({error: 'canceled'})); }
      }
      const synth = new Synth();
      Object.defineProperty(window, 'speechSynthesis', {value: synth, configurable: true});
      window.SpeechSynthesisUtterance = class { constructor(t) { this.text = t; } };
      const start = AudioScheduledSourceNode.prototype.start;
      AudioScheduledSourceNode.prototype.start = function (...a) { window.__log.push({text: '<ton>', t: performance.now()}); return start.apply(this, a); };
    })()""")
    vp = v.new_page()
    vp.on("pageerror", lambda e: errors.append("speech pageerror: " + str(e)))
    vp.goto(URL); vp.wait_for_timeout(200)
    def spoken(ms=1800):
        vp.wait_for_timeout(ms)
        l = vp.evaluate("window.__log.splice(0)")
        return l, [x["text"] for x in l]
    vp.click("button[data-open='ov-set']")
    check("Hinweis bei nur einfachen Stimmen", vp.is_visible("#voice-hint") and "Edge" in vp.inner_text("#voice-hint"))
    vp.click("#s-test")
    l, t = spoken()
    TEST = "Späher-Angriff in der Feudalzeit. Speerkämpfer bereithalten."
    check("Stimme testen: Weckton, dann Text ohne Minuten", t == ["<ton>", TEST], t)
    check("Sprache beginnt erst nach dem Weckton", len(l) > 1 and l[1]["t"] - l[0]["t"] >= 650, l)
    vp.evaluate("window.__natural(true)")
    check("Kein Hinweis mit Natural-Stimme", not vp.is_visible("#voice-hint"))
    vp.evaluate("window.__fail = true"); vp.click("#s-test")
    l, t = spoken()
    check("Stimme fällt aus: alles mit lokaler Stimme", t == ["<ton>", TEST] and {x["voice"] for x in l[1:]} == {"Microsoft Hedda"}, l)
    check("Stimme fällt aus: Meldung", "funktioniert gerade nicht" in vp.inner_text("#toast"), vp.inner_text("#toast"))
    vp.evaluate("window.__fail = false; window.__natural(false)")
    vp.keyboard.press("Escape")
    long = "Wort " * 60 + "und dann, " + "Wort " * 30 + "Ende."
    vp.fill("#answer", "## MAP\n- Feudalzeit -> Ritterzeit\n- Dorfbewohner: 20\n- Mauern bauen\n- Boni 10/15/20 %, Flanke/Pocket\n"
            "- Gebäude +10 LP in der Feudal-/Ritter-/Imperialzeit, +1 Nahkampf/+1 Durchschlagspanzerung, Angriff gg. Kamele\n"
            "- Elefanten –25 % Bonusschaden, Rammen -10 % Kosten, Bereich 5-10\n" + long + "\n\n## GEGNER\n- Speerkämpfer bauen\n")
    vp.click("#speak")
    l, t = spoken(2500)
    full = " ".join(t[1:])
    check("Vorlesen: Pfeil, Pausen, Schrägstrich-Reihen wie in den Völkertexten, Abkürzungen (R3), Minus vor Ziffern (N8)",
          full.startswith("Map. Feudalzeit, dann Ritterzeit. Dorfbewohner: 20; Mauern bauen. Boni 10, 15 und 20 %, Flanke oder Pocket. "
                          "Gebäude +10 Lebenspunkte in der Feudal-, Ritter- und Imperialzeit, +1 Nahkampf und +1 Durchschlagspanzerung, Angriff gegen Kamele. "
                          "Elefanten minus 25 % Bonusschaden, Rammen minus 10 % Kosten, Bereich 5-10; Wort"), full[:400])
    check("Vorlesen: Stücke höchstens 220 Zeichen, nichts verloren, Kapitel mit Überschrift", max(map(len, t)) <= 220 and full.count("Wort") == 90 and full.endswith("Ende. Gegner. Speerkämpfer bauen"), (full[-60:], [len(x) for x in t]))
    vp.click("#speak"); vp.wait_for_timeout(200); vp.click("#speak")
    l, t = spoken()
    check("Stopp während des Wecktons", t == ["<ton>"], t)

    # Vorlesen in Kapiteln: einfügen, Pause/Weiter, ←/→, Klick aufs Kapitel, KERN still (plan.md Z1, T13)
    sents = [f"Satz {w} ist lang genug, damit er allein ein eigenes Stück bildet und nicht mit dem nächsten verschmilzt." for w in ["eins", "zwei", "drei", "vier", "fünf", "sechs"]]
    want = ["Map. " + sents[0], sents[1], sents[2], "Mein Volk. " + sents[3], "Gegner. " + sents[4], sents[5]]
    act = lambda: (vp.inner_text("#intro-act"), vp.inner_text("#speak").split()[0])
    cls = lambda: vp.eval_on_selector_all("#tl li", "els => els.map(e => e.className)")
    vp.fill("#answer", "")
    check("Vorlesen: ohne Antwort keine Kapitel", not vp.is_visible("#coach"))
    brief = "\n".join(["## KERN", "Map: Kern bleibt still.", "Plan: still", "Achtung: still", "", "## MAP", *["- " + s for s in sents[:3]], "",
                       "## MEIN VOLK", "- " + sents[3], "", "## GEGNER", "- " + sents[4], "- " + sents[5]])
    vp.evaluate("t => navigator.clipboard.writeText(t)", brief)
    vp.evaluate("window.__ms = 400; window.__log.length = 0")
    vp.click("#answer"); vp.keyboard.press("Control+v"); vp.wait_for_timeout(1100)
    check("Vorlesen: startet nach dem Einfügen, Zeile hervorgehoben", act() == ("Pause", "Pause") and "on" in vp.get_attribute("#intro", "class") and cls() == ["next", "", ""], (act(), cls()))
    check("Vorlesen: Antwortfeld gibt den Fokus ab", vp.evaluate("document.activeElement === document.body"))
    vp.wait_for_timeout(600); vp.keyboard.press("v"); vp.wait_for_timeout(500)
    _, t1 = spoken(0)
    check("Vorlesen: V pausiert", act() == ("Weiter", "Weiter") and 1 <= len(t1) - 1 < 6, (act(), t1))
    check("Vorlesen: V landet nicht im Antwortfeld", vp.input_value("#answer") == brief, vp.input_value("#answer")[-40:])
    _, t = spoken(900)
    check("Vorlesen: bleibt in der Pause still", t == [], t)
    vp.click("#intro"); _, t2 = spoken(4500)
    check("Vorlesen: Weiter ab dem unterbrochenen Stück, alle Kapitel, KERN still", t1[1:] + t2[1:] == want and t2[0] == "<ton>", (t1, t2))
    check("Vorlesen: am Ende abgehakt", act() == ("Vorlesen", "Vorlesen") and "done" in vp.get_attribute("#intro", "class") and cls() == ["done"] * 3, (act(), cls()))

    vp.evaluate("window.__log.length = 0"); vp.keyboard.press("v"); vp.wait_for_timeout(100)
    vp.keyboard.press("ArrowRight")
    check("→ springt zum nächsten Kapitel", vp.inner_text("#intro-ch") == "Mein Volk" and cls() == ["done", "next", ""], (vp.inner_text("#intro-ch"), cls()))
    vp.keyboard.press("ArrowRight"); vp.keyboard.press("ArrowRight")
    check("→ bleibt im letzten Kapitel", vp.inner_text("#intro-ch") == "Gegner", vp.inner_text("#intro-ch"))
    vp.keyboard.press("ArrowLeft")
    _, t = spoken(2200)
    check("← springt zurück und liest dort bis zum Ende", [x for x in t if x != "<ton>"] == want[3:], t)
    vp.click("#tl li:nth-child(1) button"); vp.wait_for_timeout(100)
    check("Klick aufs Kapitel springt dorthin", vp.inner_text("#intro-ch") == "Map" and act()[0] == "Pause", (vp.inner_text("#intro-ch"), act()))
    vp.keyboard.press("Escape")
    check("Vorlesen: Esc hält an", act()[0] in ("Weiter", "Vorlesen"), act())

    vp.evaluate("window.__ms = 60; window.__natural(true); window.__log.length = 0")
    vp.evaluate("t => { const a = document.querySelector('#answer'); a.value = t; a.dispatchEvent(new Event('input')); }", "## MAP\nNeu. " + " ".join(sents))
    check("Vorlesen: neuer Text beginnt von vorn", act()[0] == "Vorlesen" and vp.inner_text("#intro-txt").startswith("Map. Neu."), vp.inner_text("#intro-txt"))
    vp.evaluate("window.__fail = true"); vp.click("#intro"); _, t = spoken(2600)
    check("Vorlesen: Stimme fällt aus, Ersatzstimme liest alles", " ".join(t[1:]) == "Map. Neu. " + " ".join(sents), t)
    vp.evaluate("window.__fail = false; window.__natural(false); window.__log.length = 0")
    vp.click("#sample"); vp.click("#intro"); _, t = spoken(4000)
    said = " ".join(t)
    heads = [h for h in ["Map.", "Mein Volk.", "Verbündete.", "Unsere Kombi.", "Gegner.", "Gegner-Kombi.", "Gegner-Erwartung."] if h in said]
    check("Beispiel: alle Kapitel mit Überschrift in Reihenfolge, Erinnerung am Ende von Map, KERN still",
          len(heads) == 7 and [said.index(h) for h in heads] == sorted(said.index(h) for h in heads)
          and "Start: Dorfzentrum bildet ohne Pause Dorfbewohner aus, Häuser vor dem Limit. Mein Volk." in said
          and said.endswith("Wenn er Kamele baut, dann Plänkler und Speerkämpfer.") and "Achtung" not in said, said[-300:])

    # KI direkt (plan.md T16) und Frage zur Lage (U21, U22). Attrappe für api.anthropic.com: Datenstrom in Byte-Stücken (trennt auch Umlaute),
    # dazu eine Spracherkennung, die window.__heard „hört“.
    API_MOCK = """(() => {
      window.__reqs = []; window.__api = null; window.__end = 0; window.__heard = '';
      const real = window.fetch;
      window.fetch = (u, o) => {
        if (!String(u).startsWith('https://api.anthropic.com/')) return real(u, o);
        window.__reqs.push({url: String(u), headers: o.headers, body: JSON.parse(o.body)});
        const a = window.__api;
        if (a.status) return Promise.resolve(new Response(JSON.stringify(a.json || {}), {status: a.status, headers: {'content-type': 'application/json'}}));
        const bytes = new TextEncoder().encode(a.sse); let i = 0;
        const body = new ReadableStream({pull(c) { return new Promise(res => setTimeout(() => {
          if (i < bytes.length) { c.enqueue(bytes.slice(i, i + a.size)); i += a.size; } else { window.__end = performance.now(); c.close(); } res(); }, a.ms)); }});
        return Promise.resolve(new Response(body, {status: 200, headers: {'content-type': 'text/event-stream'}}));
      };
      window.SpeechRecognition = class { start() { setTimeout(() => { this.onresult({results: [Object.assign([{transcript: window.__heard}], {isFinal: true})]}); this.onend(); }, 100); } stop() {} abort() {} };
    })()"""
    def sse(text, piece=40):
        ev = lambda name, d: f"event: {name}\ndata: {json.dumps(d, ensure_ascii=False)}\n\n"
        out = [ev("message_start", {"type": "message_start", "message": {"id": "msg_test", "type": "message", "role": "assistant", "model": "claude-opus-5-5", "content": [], "stop_reason": None, "usage": {"input_tokens": 1, "output_tokens": 1}}}),
               ev("content_block_start", {"type": "content_block_start", "index": 0, "content_block": {"type": "thinking", "thinking": "", "signature": ""}}),
               ev("content_block_delta", {"type": "content_block_delta", "index": 0, "delta": {"type": "signature_delta", "signature": "sig"}}),
               ev("content_block_stop", {"type": "content_block_stop", "index": 0}), ev("ping", {"type": "ping"}),
               ev("content_block_start", {"type": "content_block_start", "index": 1, "content_block": {"type": "text", "text": ""}})]
        out += [ev("content_block_delta", {"type": "content_block_delta", "index": 1, "delta": {"type": "text_delta", "text": text[i:i + piece]}}) for i in range(0, len(text), piece)]
        out += [ev("content_block_stop", {"type": "content_block_stop", "index": 1}),
                ev("message_delta", {"type": "message_delta", "delta": {"stop_reason": "end_turn", "stop_sequence": None}, "usage": {"output_tokens": 99}}), ev("message_stop", {"type": "message_stop"})]
        return "".join(out)
    ac = b.new_context(viewport={"width": 1600, "height": 1000})
    ac.grant_permissions(["clipboard-read", "clipboard-write"], origin=f"http://127.0.0.1:{port}")
    ac.route("https://raw.githubusercontent.com/**", serve_fixture)
    ac.route("https://fonts.googleapis.com/**", lambda r: r.abort())
    ac.add_init_script(SPEECH_MOCK); ac.add_init_script(API_MOCK)
    ap = ac.new_page()
    ap.on("pageerror", lambda e: errors.append("api pageerror: " + str(e)))
    ap.goto(URL); ap.wait_for_timeout(200)
    ap.click("#dstat"); ap.click("#d-update")
    ap.wait_for_function("document.querySelector('#d-msg').textContent.includes('Völker')", timeout=5000)
    ap.keyboard.press("Escape")
    ap.evaluate("g => localStorage.setItem('aoe2b.game.v1', JSON.stringify(g))", {"map": "Arena", "mode": "2v2", "pos": "flank", "own": ["Franks", "Britons"], "enemy": ["Mongols", "Aztecs"]})
    ap.reload(); ap.wait_for_timeout(300)
    def heard(ms):
        ap.wait_for_timeout(ms)
        l = ap.evaluate("window.__log.splice(0)")
        return l, [x["text"] for x in l if x["text"] != "<ton>"]
    last_req = lambda: ap.evaluate("window.__reqs[window.__reqs.length - 1]")
    blur = lambda: ap.evaluate("document.activeElement.blur()")

    # Ohne Schlüssel: alles wie bisher über die Zwischenablage, auch die Frage
    check("Ohne Schlüssel: Prompt und Frage werden kopiert", ap.inner_text("#copy").startswith("Prompt kopieren") and ap.inner_text("#q-send") == "Frage kopieren", (ap.inner_text("#copy"), ap.inner_text("#q-send")))
    ap.click("#sample")
    ap.click("#q"); ap.keyboard.type("Was tun gegen Ritter?"); ap.keyboard.press("Enter"); ap.wait_for_timeout(200)
    fp = ap.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")  # Zwischenablage unter Windows: CRLF
    check("Frage kopiert: Spieldaten, Briefing, Regeln, Antwortformat, die Frage zuletzt",
          fp.startswith("Du bist mein Coach") and "Das Spiel läuft." in fp and "# SPIEL\n- Modus: 2v2\n- Map: Arena (Land, Startmauern: Steinwall ohne Tor)\n" in fp and "## Franken (Franks)" in fp
          and "# BRIEFING (habe ich zu Spielbeginn gehört)\n## KERN\nMap: Offen" in fp and "# ANTWORTFORMAT\nHöchstens drei Stichpunkte" in fp
          and fp.endswith("\n\n# FRAGE\nWas tun gegen Ritter?") and "# AUSGABEFORMAT" not in fp and "# START-VORLAGE" not in fp and "BISHERIGE" not in fp,
          [x for x in ["Das Spiel läuft.", "- Map: Arena (Land, Startmauern: Steinwall ohne Tor)\n", "## Franken (Franks)", "# BRIEFING (habe ich zu Spielbeginn gehört)\n## KERN\nMap: Offen", "# ANTWORTFORMAT\nHöchstens"] if x not in fp] or fp[:500])
    check("Frage: dieselben Regeln wie im Briefing (Fakten, Konter N4, keine Minuten Z3, vorlesbar N8)",
          all(x in fp for x in ["nur aus den VÖLKER-FAKTEN übernehmen", "nichts, was bei ihm unter „Fehlt“ steht", "Keine Minuten- oder Uhrzeitangaben", "Die Antwort wird mir vorgelesen: keine Pfeile", "Teamboni wirken"]))
    check("Ohne Schlüssel: kein Abruf, Frage bleibt im Feld", ap.evaluate("window.__reqs.length") == 0 and ap.input_value("#q") == "Was tun gegen Ritter?")
    ap.fill("#q", ""); blur(); ap.keyboard.press("Enter")
    check("Enter setzt den Cursor in die Frage", ap.evaluate("document.activeElement.id") == "q")
    ap.keyboard.press("Escape")
    check("Esc verlässt die Frage", ap.evaluate("document.activeElement.id") != "q")

    # Schlüssel: eigener Speicherplatz, nie im Export
    ap.click("button[data-open='ov-set']"); ap.fill("#s-key", "sk-ant-test-123"); ap.keyboard.press("Escape")
    s = ap.evaluate("localStorage.getItem('aoe2b.settings.v1') || ''")
    check("Schlüssel getrennt gespeichert, nicht bei den Einstellungen", ap.evaluate("JSON.parse(localStorage.getItem('aoe2b.apikey.v1'))") == "sk-ant-test-123" and "sk-ant" not in s, s)
    ap.click("button[data-open='ov-cards']"); ap.click("#ov-cards details summary"); ap.click("#k-export"); ap.wait_for_timeout(100)
    check("Schlüssel nicht im Export, Modell schon", "sk-ant" not in ap.input_value("#k-io") and '"model":"claude-opus-5-5"' in ap.input_value("#k-io"), ap.input_value("#k-io")[-200:])
    ap.keyboard.press("Escape")
    check("Mit Schlüssel: Briefing holen und Fragen", ap.inner_text("#copy").startswith("Briefing holen") and ap.inner_text("#q-send") == "Fragen")

    # Briefing direkt: Vorlesen ab dem ersten fertigen Kapitel, neue Kapitel hängen sich an
    ap.evaluate("t => { window.__api = {sse: t, size: 31, ms: 80}; window.__ms = 400; window.__log.length = 0; }", sse(brief))
    blur(); ap.keyboard.press("Control+Enter"); ap.wait_for_timeout(300)
    check("Briefing kommt: der Knopf zeigt es", ap.inner_text("#copy").startswith("Briefing kommt"), ap.inner_text("#copy"))
    ap.wait_for_function("window.__log.some(x => x.text.includes('Satz sechs'))", timeout=25000)
    l, t = heard(100)
    r = ap.evaluate("window.__reqs[0]"); h, body = r["headers"], r["body"]
    check("Briefing direkt: Kopfzeilen der Claude API", r["url"] == "https://api.anthropic.com/v1/messages" and h.get("x-api-key") == "sk-ant-test-123" and h.get("anthropic-version") == "2026-10-21"
          and h.get("anthropic-dangerous-direct-browser-access") == "true" and h.get("anthropic-beta") == "server-side-fallback-2026-07-01", h)
    check("Briefing direkt: Opus 5.5, Datenstrom, wenig Nachdenken, Ausweichmodell, genau der Prompt", body["model"] == "claude-opus-5-5" and body["stream"] is True and body["output_config"] == {"effort": "low"}
          and body["fallbacks"] == "default" and body["messages"] == [{"role": "user", "content": [{"type": "text", "text": ap.input_value("#prompt")}]}], {k: v for k, v in body.items() if k != "messages"})
    first = next((x["t"] for x in l if x["text"] != "<ton>"), 1e9)
    check("Briefing direkt: Vorlesen beginnt, bevor die Antwort fertig ist", first < ap.evaluate("window.__end"), (first, ap.evaluate("window.__end")))
    check("Briefing direkt: alle Kapitel in Reihenfolge, nichts doppelt, KERN still", t == want, t)
    check("Briefing direkt: Antwort im Feld und gespeichert, Knopf wieder frei", ap.input_value("#answer") == brief and ap.evaluate("JSON.parse(localStorage.getItem('aoe2b.answer.v1'))") == brief
          and ap.inner_text("#copy").startswith("Briefing holen") and "Kern bleibt still" in ap.inner_text("#core"))

    # Frage direkt: fester Teil mit Zwischenspeicher, Antwort wird Zeile für Zeile vorgelesen
    A1 = "- Speerkämpfer an die Holzfäller stellen.\n- Plänkler dazu bauen.\n"
    ap.evaluate("t => { window.__api = {sse: t, size: 23, ms: 30}; window.__log.length = 0; }", sse(A1, 9))
    ap.click("#q"); ap.keyboard.type("Gegner baut Ritter"); ap.keyboard.press("Enter")
    ap.wait_for_function("window.__log.some(x => x.text.includes('Plänkler'))", timeout=10000)
    l, t = heard(100)
    c = last_req()["body"]["messages"][0]["content"]
    check("Frage direkt: fester Teil mit Zwischenspeicher samt Briefing, die Frage dahinter", len(c) == 2 and c[0].get("cache_control") == {"type": "ephemeral"}
          and "# BRIEFING (habe ich zu Spielbeginn gehört)\n" + brief.strip() + "\n\n# REGELN" in c[0]["text"] and c[0]["text"].endswith("was ich nachsehen soll.") and c[1]["text"] == "# FRAGE\nGegner baut Ritter", c[1]["text"][:200])
    check("Frage direkt: Antwort wird gleich vorgelesen", " ".join(t) == "Speerkämpfer an die Holzfäller stellen. Plänkler dazu bauen.", t)
    check("Frage direkt: Antwort angezeigt und gespeichert, Feld leer", "Plänkler dazu bauen." in ap.inner_text("#asks .qa.new") and ap.input_value("#q") == ""
          and ap.evaluate("JSON.parse(localStorage.getItem('aoe2b.asks.v1'))") == [{"q": "Gegner baut Ritter", "a": A1.strip()}])
    A2 = "- Burg bauen und Pikeniere dazu.\n"
    ap.evaluate("t => { window.__api = {sse: t, size: 23, ms: 30}; window.__log.length = 0; }", sse(A2, 9))
    ap.click("#q"); ap.keyboard.type("Und jetzt Elefanten?"); ap.keyboard.press("Enter")
    ap.wait_for_function("window.__log.some(x => x.text.includes('Pikeniere'))", timeout=10000)
    l, t = heard(100)
    c2 = last_req()["body"]["messages"][0]["content"]
    check("Zweite Frage: fester Teil unverändert, bisherige Frage samt Antwort davor", c2[0]["text"] == c[0]["text"]
          and c2[1]["text"] == "# BISHERIGE FRAGEN IN DIESEM SPIEL\nFrage: Gegner baut Ritter\nAntwort:\n" + A1.strip() + "\n\n# FRAGE\nUnd jetzt Elefanten?", c2[1]["text"])
    qs = ap.eval_on_selector_all("#asks .qq", "els => els.map(e => e.textContent)")
    check("Neueste Frage oben", qs == ["Und jetzt Elefanten?", "Gegner baut Ritter"], qs)
    ap.screenshot(path=f"{SHOTS}/6_frage.png")
    ap.click("#asks .qa:not(.new) .qq"); l, t = heard(2500)
    check("Klick auf eine Frage liest ihre Antwort noch einmal", " ".join(t) == "Speerkämpfer an die Holzfäller stellen. Plänkler dazu bauen.", t)

    # Diktieren (U22): D, sprechen, die Frage geht von selbst ab
    check("Diktieren-Knopf da, wenn der Browser Spracherkennung hat", ap.is_visible("#q-mic"))
    ap.evaluate("t => { window.__heard = 'Gegner baut Türme'; window.__api = {sse: t, size: 50, ms: 20}; window.__log.length = 0; }", sse("- Rammen bauen.\n"))
    blur(); ap.keyboard.press("d"); l, t = heard(2500)
    tail = last_req()["body"]["messages"][0]["content"][1]["text"]
    check("D: Diktat geht als Frage ab, die Antwort wird vorgelesen", tail.endswith("# FRAGE\nGegner baut Türme") and t == ["Rammen bauen."], (tail[-60:], t))

    # Haiku hat kein Ausweichmodell; Fehler verständlich melden
    ap.click("button[data-open='ov-set']"); ap.select_option("#s-model", "claude-haiku-5-5"); ap.keyboard.press("Escape")
    ap.evaluate("t => { window.__api = {sse: t, size: 50, ms: 10}; }", sse("- Weiter so.\n"))
    ap.fill("#q", "Alles gut?"); ap.keyboard.press("Enter"); ap.wait_for_timeout(500)
    r = last_req()
    check("Haiku: ohne Ausweichmodell", r["body"]["model"] == "claude-haiku-5-5" and "fallbacks" not in r["body"] and "anthropic-beta" not in r["headers"], r["headers"])
    ap.evaluate("() => { window.__api = {status: 401, json: {type: 'error', error: {type: 'authentication_error', message: 'invalid x-api-key'}}}; }")
    ap.fill("#q", "Test"); ap.keyboard.press("Enter"); ap.wait_for_timeout(400)
    check("Falscher Schlüssel: verständliche Meldung, auch an der Frage", "API-Schlüssel ungültig" in ap.inner_text("#toast") and "API-Schlüssel ungültig" in ap.inner_text("#asks .qa.new"), ap.inner_text("#toast"))
    ap.evaluate("t => { window.__api = {sse: t, size: 40, ms: 10}; }", 'event: error\ndata: {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}\n\n')
    ap.fill("#q", "Test"); ap.keyboard.press("Enter"); ap.wait_for_timeout(400)
    check("Fehler im Datenstrom: Meldung", "überlastet" in ap.inner_text("#toast"), ap.inner_text("#toast"))
    ap.evaluate("() => { window.__api = {status: 529, json: {type: 'error', error: {type: 'overloaded_error', message: 'Overloaded'}}}; }")
    blur(); ap.keyboard.press("Control+Enter"); ap.wait_for_timeout(400)
    check("Briefing überlastet: Meldung mit Hinweis auf den Prompt, Knopf wieder frei", "überlastet" in ap.inner_text("#toast") and "Prompt ansehen" in ap.inner_text("#toast")
          and ap.inner_text("#copy").startswith("Briefing holen"), (ap.inner_text("#toast"), ap.inner_text("#copy")))
    ap.keyboard.press("Alt+n"); ap.wait_for_timeout(200)
    check("Neues Spiel leert die Fragen", ap.inner_text("#asks") == "" and ap.evaluate("JSON.parse(localStorage.getItem('aoe2b.asks.v1'))") == [])
    b.close()

srv.shutdown()
print("\nErrors:", errors if errors else "keine")
fails = [r for r in results if not r[1]]
print(f"{len(results) - len(fails)}/{len(results)} bestanden")
