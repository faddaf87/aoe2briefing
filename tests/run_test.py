import json, os, sys, time, threading, http.server, socketserver, functools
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
    po = stored["civs"]["Poles"]["de"]
    check("Polen: Mühle → Gutshof unter Ersetzt, nicht unter Fehlt", po["replaced"] == [{"from": ["Mühle"], "to": "Gutshof"}] and "Mühle" not in N("Poles", "missing"), po)
    check("Polen: Gebäude-Erklärung aus dem Hilfetext", po["buildings"] == [{"n": "Gutshof", "text": "Ersetzt die Mühle. Testtext."}], po["buildings"])
    check("Versteckte Einzel-Tech nicht gemeldet", not any("Versteckter" in x["n"] for c in stored["civs"].values() for x in c["de"]["missing"] + c["de"]["rare"]))
    check("Antike gefiltert", "Egyptians" not in stored["civs"])

    # Tastatur-Durchlauf 3v3
    pg.click("#f-map")
    pg.keyboard.type("arab"); pg.keyboard.press("Tab")
    pg.keyboard.type("3"); pg.keyboard.press("Tab")
    check("Positionsfeld sichtbar bei 3v3", pg.is_visible("#row-pos"))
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
    for s in ["Modus: 3v3", "Map: Arabia", "Meine Position: Pocket", "Ich – Pocket (Mitte): Franken (Franks)",
              "## Dänen (Danes) – KEINE GEPRÜFTEN DATEN", "## xyzneu – KEINE GEPRÜFTEN DATEN", "- Fehlt (haben die meisten Völker): ",
              "Flanke/Pocket", "## ZEITPLAN", "Keine geprüfte Map-Karte"]:
        check("Prompt enthält: " + s, s in prompt)
    check("Prompt verlangt Stichpunkte ohne Füllwörter", "8. Stil: " in prompt and "Stichpunkte im Telegrammstil" in prompt and "Keine Quellenverweise" in prompt)
    check("Prompt fordert selbst keine Quelle und keine Absicherung an", "nenne die Quelle" not in prompt and "wahrscheinlich vorhat" not in prompt and "unsicher bist" not in prompt)
    check("Prompt: Start nur im SPRECHTEXT, Zeitplan ab 05:00", "Mein Start sind alle Schritte der START-VORLAGE" in prompt and "frühestens 05:00" in prompt and "01:00" not in prompt)
    check("Prompt: SPRECHTEXT endet mit Zusammenfassung des Starts", "„Zusammenfassung für die ersten fünf Minuten.“" in prompt and "jeder Schritt nur einmal" not in prompt)
    check("Prompt: SPRECHTEXT bis zwei Minuten", "60 bis 120 Sekunden" in prompt)
    check("Ohne Antwort kein Intro-Hinweis im Zeitplan", not pg.is_visible("#tl-note"))
    check("Azteken-Fakten im Prompt", "## Azteken (Aztecs)" in prompt and "Stall" in prompt)
    with open(f"{SHOTS}/prompt_3v3.txt", "w") as f: f.write(prompt)
    # Paket B: Map-Typ, Map-Karte, Seekriegs-Filter (A4)
    check("Map-Zeile mit Typ", "- Map: Arabia (Land)" in prompt, prompt[:400])
    check("Land-Map: Seekrieg entfernt", "Seekriegs-Einträge sind entfernt, weil die Map keinen Seekrieg hat." in prompt and "Galeone" not in prompt)
    check("Regel 3: Map-Fakten nur aus der MAP-KARTE", "3. Map-Fakten nur aus der MAP-KARTE." in prompt)
    pl = pg.input_value("#prompt")
    check("Land-Map: Start-Vorlage Standard Land samt Regel 4", "\n\n# START-VORLAGE: STANDARD LAND (geprüft)\n1. Das Dorfzentrum bildet ohne Pause Dorfbewohner aus." in pl
          and "\n9. Webstuhl erforschen" in pl and "\n4. Den Start im SPRECHTEXT baust du aus der START-VORLAGE" in pl and pl.index("# START-VORLAGE") < pl.index("# VÖLKER-FAKTEN"))
    def set_map(m):
        pg.fill("#f-map", m); pg.keyboard.press("Tab"); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(50)
        return pg.input_value("#prompt")
    pc = set_map("Coastal")
    check("Hybrid-Map: Seekrieg bleibt, keine Start-Vorlage", "- Map: Coastal (Hybrid)\n" in pc and "Galeone" in pc and "Seekriegs-Einträge" not in pc
          and "# START-VORLAGE" not in pc and "4. Für diese Map gibt es keine START-VORLAGE" in pc and "ersten fünf Spielminuten" in pc)
    pa = set_map("african clearing")
    check("African Clearing: Typ, Nomad-Start, geprüfte Karte",
          all(s in pa for s in ["- Map: African Clearing (Land, Nomad-Start)", "# MAP-KARTE: African Clearing (geprüft)\nFakten:\n- Nomad-Start:",
                                "\nBewährt:\n- Dorfzentrum sofort bauen", "Seekriegs-Einträge sind entfernt",
                                "# START-VORLAGE: NOMAD (geprüft)\n1. Die Dorfbewohner finden", "Mein Start sind alle Schritte der START-VORLAGE"]) and "Galeone" not in pa, pa[:1500])
    check("Map-Flag: Typ und geprüfte Karte", pg.inner_text("#mapflag") == "Land, Nomad-Start · geprüfte Map-Karte vorhanden", pg.inner_text("#mapflag"))
    pu = set_map("Meine Testmap")
    check("Unbekannte Map: Typ unbekannt, nur Rückfall", "- Map: Meine Testmap (Typ unbekannt)\n" in pu and "# MAP-KARTE\nKeine geprüfte Map-Karte vorhanden.\n" in pu
          and "Fakten:" not in pu and "Seekriegs-Einträge" not in pu and "Galeone" in pu and "# START-VORLAGE" not in pu)
    pb = set_map("Budapest")
    check("Budapest: Land ohne Start-Vorlage", "- Map: Budapest (Land)" in pb and "# START-VORLAGE" not in pb and "Seekriegs-Einträge sind entfernt" in pb)
    pn = set_map("Nomad")
    check("Nomad: Typ unbekannt, Nomad-Vorlage", "- Map: Nomad (Typ unbekannt, Nomad-Start)" in pn and "# START-VORLAGE: NOMAD (geprüft)" in pn and "Galeone" in pn)
    set_map("Arabia")

    # Mausauswahl + Moduswechsel 2v2
    pg.click("#f-mode"); pg.keyboard.type("2"); pg.keyboard.press("Enter")
    check("Positionsfeld weg bei 2v2", not pg.is_visible("#row-pos"))
    labels = pg.eval_on_selector_all("#own label", "els => els.map(e => e.textContent)")
    check("Labels 2v2", labels == ["Ich", "Partner"], labels)
    p2 = pg.input_value("#prompt")
    check("2v2: keine Positionsangabe, Regel ohne Flanke", "Meine Position" not in p2 and "keine Flanke und keine Pocket" in p2)
    # Klickauswahl in Liste
    pg.click("#f-e1"); pg.keyboard.type("sar")
    pg.click("#c-e1 li[data-i='0']")
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Klick wählt Sarazenen", g["enemy"][1] == "Saracens", g["enemy"])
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

    # Antwort einfügen (Beispiel) + Coach
    pg.click("#sample")
    pg.wait_for_timeout(200)
    core = pg.eval_on_selector_all("#core .ln b", "els => els.map(e => e.textContent)")
    check("KERN-Zeilen", core == ["Map", "Plan", "Achtung"], core)
    secs = pg.eval_on_selector_all("#secs > .sec h2, #secs > details summary", "els => els.map(e => e.textContent)")
    check("Abschnitte gerendert", len(secs) >= 7, secs)
    n_tl = pg.eval_on_selector_all("#tl li", "els => els.length")
    check("Zeitplan 6 Einträge", n_tl == 6, n_tl)
    y = [pg.locator(s).bounding_box()["y"] for s in ("#intro", "#tl-note", "#tl li:first-child")]
    check("Hinweis auf das Intro zwischen Intro und erstem Zeitplan-Eintrag", "ersten fünf Minuten" in pg.inner_text("#tl-note") and y == sorted(set(y)), y)
    check("Zusammenfassung bleibt Teil des SPRECHTEXTs", "Zusammenfassung für die ersten fünf Minuten." in pg.text_content(".sec.s-speech"))
    check("Empty-State weg", not pg.is_visible("#empty"))
    pg.click("#c-start")
    pg.wait_for_timeout(3400)
    clock = pg.inner_text("#clock")
    check("Uhr läuft mit Faktor 1,7 (~00:05)", clock in ("00:05", "00:06"), clock)
    nxt = pg.inner_text("#c-next")
    check("Hinweis 00:05 ausgelöst", "Test: der Zeitplan läuft" in nxt, nxt)
    done = pg.eval_on_selector_all("#tl li.done", "els => els.length")
    check("Erster Eintrag erledigt", done == 1, done)
    pg.screenshot(path=f"{SHOTS}/3_briefing_desktop.png", full_page=True)
    pg.keyboard.press("Escape")
    pg.click("body", position={"x": 5, "y": 300})
    pg.keyboard.press("Space")  # Pause
    t1 = pg.inner_text("#clock"); pg.wait_for_timeout(1300); t2 = pg.inner_text("#clock")
    check("Leertaste pausiert", t1 == t2, (t1, t2))
    pg.fill("#c-set", "08:50"); pg.keyboard.press("Enter")
    check("Uhr stellen", pg.inner_text("#clock") == "08:50")
    done = pg.eval_on_selector_all("#tl li.done", "els => els.length")
    check("Frühere Einträge still erledigt", done == 2, done)
    pg.keyboard.press("ArrowRight")
    check("Pfeil rechts +10 s", pg.inner_text("#clock") == "09:00", pg.inner_text("#clock"))

    # Echte Antwort mit Abweichungen im Format
    weird = ("Klar, hier ist dein Briefing:\n\n**SPRECHTEXT**\nKurz und gut.\n\n### KERN\n- **Map:** offen\n- **Plan:** Bogen\n- **Achtung:** Rammen\n\n"
             "## GEGNER\n### Gegner 1: Mongolen\n- schnell\n\n## ZEITPLAN\n- `05:00 | eins`\n- 10:30 – zwei\n1. 12:00: drei\n| Zeit | Hinweis |\n|---|---|\n")
    pg.fill("#answer", weird)
    pg.wait_for_timeout(150)
    core = pg.eval_on_selector_all("#core .ln b", "els => els.map(e => e.textContent)")
    check("Robust: fett/### Überschriften", core == ["Map", "Plan", "Achtung"], core)
    n_tl = pg.eval_on_selector_all("#tl li", "els => els.length")
    check("Robust: Zeitformate", n_tl == 3, n_tl)
    enemy_h4 = pg.eval_on_selector_all(".sec.s-enemy h4", "els => els.map(e => e.textContent)")
    check("Unterüberschrift 'Gegner 1: Mongolen' bleibt im Abschnitt", enemy_h4 == ["Gegner 1: Mongolen"], enemy_h4)

    pg.fill("#answer", weird[weird.index("### KERN"):])
    check("Ohne SPRECHTEXT kein Hinweis auf das Intro", pg.is_visible("#intro") and not pg.is_visible("#tl-note"))

    # Neues Spiel
    pg.click("#sample")
    pg.keyboard.press("Alt+n")
    g = pg.evaluate("JSON.parse(localStorage.getItem('aoe2b.game.v1'))")
    check("Neues Spiel leert", g["map"] == "" and all(v == "" for v in g["own"] + g["enemy"]) and g["mode"] == "2v2", g)
    check("Fokus auf Map", pg.evaluate("document.activeElement.id") == "f-map")

    # Persistenz nach Reload
    pg.reload(); pg.wait_for_timeout(300)
    check("Nach Reload: Daten + Karten da", "heute" in pg.inner_text("#dstat") and pg.evaluate("Object.keys(JSON.parse(localStorage.getItem('aoe2b.cards.v1'))).length") == 1)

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
    v.add_init_script("""(() => {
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
    check("Stimme testen: Weckton, Minute, Text", t == ["<ton>", "Minute 8", "Feudalzeit in zwei Minuten. Speerkämpfer bereithalten."], t)
    check("Sprache beginnt erst nach dem Weckton", len(l) > 1 and l[1]["t"] - l[0]["t"] >= 650, l)
    vp.evaluate("window.__natural(true)")
    check("Kein Hinweis mit Natural-Stimme", not vp.is_visible("#voice-hint"))
    vp.evaluate("window.__fail = true"); vp.click("#s-test")
    l, t = spoken()
    check("Stimme fällt aus: alles mit lokaler Stimme", t == ["<ton>", "Minute 8", "Feudalzeit in zwei Minuten. Speerkämpfer bereithalten."] and {x["voice"] for x in l[1:]} == {"Microsoft Hedda"}, l)
    check("Stimme fällt aus: Meldung", "funktioniert gerade nicht" in vp.inner_text("#toast"), vp.inner_text("#toast"))
    vp.evaluate("window.__fail = false; window.__natural(false)")
    vp.keyboard.press("Escape")
    long = "Wort " * 60 + "und dann, " + "Wort " * 30 + "Ende."
    vp.fill("#answer", "## SPRECHTEXT\n- Feudalzeit -> Ritterzeit\n- Dorfbewohner: 20\n- Mauern bauen\n" + long + "\n\n## ZEITPLAN\n05:00 | Speerkämpfer bauen\n")
    vp.click("#speak")
    l, t = spoken(2500)
    full = " ".join(t[1:])
    check("Vorlesen: Pfeil, Pausen, keine Minute", full.startswith("Feudalzeit, dann Ritterzeit. Dorfbewohner: 20; Mauern bauen. Wort") and "Minute" not in full, full[:120])
    check("Vorlesen: Stücke höchstens 220 Zeichen, nichts verloren", max(map(len, t)) <= 220 and full.count("Wort") == 90 and full.endswith("Ende."), [len(x) for x in t])
    vp.click("#speak"); vp.wait_for_timeout(200); vp.click("#speak")
    l, t = spoken()
    check("Stopp während des Wecktons", t == ["<ton>"], t)
    vp.fill("#c-set", "04:59"); vp.keyboard.press("Enter"); vp.click("#c-start")
    l, t = spoken(2500)
    check("Zeitplan: Weckton, Minute 5, Hinweis", t == ["<ton>", "Minute 5", "Speerkämpfer bauen"], t)
    nxt = vp.inner_text("#c-next")
    check("Minute nur im Ton, nicht in der Anzeige", nxt == "Jetzt: Speerkämpfer bauen" and "Minute 5" not in vp.inner_text("body"), nxt)

    # Intro: einfügen, Pause/Weiter, Zeitplan-Hinweis dazwischen (plan.md T13)
    sents = [f"Satz {w} ist lang genug, damit er allein ein eigenes Stück bildet und nicht mit dem nächsten verschmilzt." for w in ["eins", "zwei", "drei", "vier", "fünf", "sechs"]]
    act = lambda: (vp.inner_text("#intro-act"), vp.inner_text("#speak").split()[0])
    vp.click("#c-reset"); vp.fill("#answer", "")
    check("Intro: ohne Antwort keine Zeile", not vp.is_visible("#intro"))
    brief = "\n".join(["## SPRECHTEXT", " ".join(sents), "", "## ZEITPLAN", "05:00 | Speerkämpfer bauen"])
    vp.evaluate("t => navigator.clipboard.writeText(t)", brief)
    vp.evaluate("window.__ms = 400; window.__log.length = 0")
    vp.click("#answer"); vp.keyboard.press("Control+v"); vp.wait_for_timeout(1100)
    check("Intro: startet nach dem Einfügen, Zeile hervorgehoben", act() == ("Pause", "Pause") and "on" in vp.get_attribute("#intro", "class"), act())
    check("Intro: Antwortfeld gibt den Fokus ab", vp.evaluate("document.activeElement === document.body"))
    vp.wait_for_timeout(600); vp.keyboard.press("v"); vp.wait_for_timeout(500)
    _, t1 = spoken(0)
    check("Intro: V pausiert", act() == ("Weiter", "Weiter") and 1 <= len(t1) - 1 < 6, (act(), t1))
    check("Intro: V landet nicht im Antwortfeld", vp.input_value("#answer") == brief, vp.input_value("#answer")[-40:])
    _, t = spoken(900)
    check("Intro: bleibt in der Pause still", t == [], t)
    vp.click("#intro"); _, t2 = spoken(4500)
    check("Intro: Weiter ab dem unterbrochenen Stück, nichts verloren", t1[1:] + t2[1:] == sents and t2[0] == "<ton>", (t1, t2))
    check("Intro: am Ende abgehakt", act() == ("Vorlesen", "Vorlesen") and "done" in vp.get_attribute("#intro", "class"), act())

    vp.fill("#c-set", "04:59"); vp.keyboard.press("Enter")
    vp.click("#intro"); vp.wait_for_timeout(1000)
    vp.keyboard.press("Space")
    check("Leertaste startet nach Klick aufs Intro die Uhr, Intro läuft weiter", "Pause" in vp.inner_text("#c-start") and act()[0] == "Pause", (vp.inner_text("#c-start"), act()))
    _, t = spoken(4500)
    i = t.index("Minute 5") if "Minute 5" in t else -1
    check("Hinweis unterbricht das Intro zwischen zwei Stücken", 1 < i < len(t) - 2 and t[i + 1] == "Speerkämpfer bauen", t)
    check("Intro läuft nach dem Hinweis vollständig weiter, nur ein Weckton", t[:1] + t[1:i] + t[i + 2:] == ["<ton>"] + sents, t)

    vp.click("#c-reset"); vp.fill("#c-set", "04:59"); vp.keyboard.press("Enter")
    vp.click("#intro"); vp.wait_for_timeout(1000); vp.keyboard.press("Escape")
    check("Intro: Esc hält an", act()[0] in ("Weiter", "Vorlesen"), act())
    vp.evaluate("window.__log.length = 0"); vp.keyboard.press("Space"); _, t = spoken(2600)
    check("Hinweis kommt auch bei pausiertem Intro, Intro bleibt pausiert", t == ["<ton>", "Minute 5", "Speerkämpfer bauen"] and act()[0] in ("Weiter", "Vorlesen"), (t, act()))

    vp.click("#c-reset"); vp.evaluate("window.__ms = 60; window.__natural(true); window.__log.length = 0")
    vp.evaluate("t => { const a = document.querySelector('#answer'); a.value = t; a.dispatchEvent(new Event('input')); }", "## SPRECHTEXT\nNeu. " + " ".join(sents))
    check("Intro: neuer Text beginnt von vorn", act()[0] == "Vorlesen" and vp.inner_text("#intro-txt").startswith("Neu."), vp.inner_text("#intro-txt"))
    vp.evaluate("window.__fail = true"); vp.click("#intro"); _, t = spoken(2600)
    check("Intro: Stimme fällt aus, Ersatzstimme liest alles", " ".join(t[1:]) == "Neu. " + " ".join(sents), t)
    vp.evaluate("window.__fail = false; window.__natural(false); window.__log.length = 0")
    vp.click("#sample"); vp.click("#intro"); _, t = spoken(3000)
    check("Intro: Zusammenfassung wird zum Schluss gesprochen", " ".join(t).endswith("eigene Ritter. Zusammenfassung für die ersten fünf Minuten. Schafe mit dem Kundschafter suchen. Schafe zum Dorfzentrum bringen."), t)
    b.close()

srv.shutdown()
print("\nErrors:", errors if errors else "keine")
fails = [r for r in results if not r[1]]
print(f"{len(results) - len(fails)}/{len(results)} bestanden")
