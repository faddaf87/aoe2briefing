# aoe2briefing – Plan und Übergabe

Stand: 13.12.2026 · Prototyp 0.2 · **Das Projekt ruht bis zum nächsten Spieleabend.**

Dieses Dokument ist die Grundlage für die Weiterarbeit, z. B. mit Claude Code. Aufbau:

- §1 **Stand der Dinge**: was die App heute kann, was geprüft ist und wo ihre Grenzen liegen.
- §2 Ziel und Rahmenbedingungen.
- §3 **Geltende Entscheidungen**, je eine Zeile mit Kennung und Grund.
- §4 **Offen**: der nächste Spieleabend, offene Entscheidungen, Ideen, Veröffentlichung. Ersetzt die frühere Roadmap.
- §5 **Zurückgestellt**, §6 **Verworfen oder entfallen**.
- §7 Technik zum Nachschlagen, §8 Tests, §9 Entwurf „Konter-Einheiten“, §10 Arbeitsregeln.

Begriffe: **Inhaber** ist der Projektinhaber. Er spielt (Gelegenheitsspieler), gibt die Richtung vor und entscheidet. **Map** ist die Spielkarte, die ein Map-Skript erzeugt (z. B. Arena). Eine **Map-Karte** ist der kurze, geprüfte Steckbrief einer Map, den die App in den Prompt setzt.

Kennungen: G Grundsätzliches, D Daten, M Map, S Start, U Bedienung, Z Zeitangaben, T Technik, R externe Prüfung des Prompts (04.12.2026), N Nachtrag zum Prompt (04.12.2026), E Rückmeldung aus dem ersten echten Spiel (06.12.2026). Code und Tests verweisen auf diese Kennungen („plan.md N5“); jede ist unten zu finden, meist als Zeile in §3, §4, §5 oder §6. A1 bis A8, B1 bis B5, C1, C2 und die Pakete D bis H sind Aufträge aus `docs/prompt-v2/Auftrag.md`. Wie die Entscheidungen zustande kamen, steht ausführlich in der Git-Historie dieser Datei.

---

## 1. Stand der Dinge

### 1.1 Was die App ist
`index.html` ist eine Web-App in einer Datei: Vanilla-JS, kein Build, keine Abhängigkeiten außer Google Fonts. Sie liefert zu Beginn eines Spiels von *Age of Empires II: Definitive Edition* ein Briefing, liest es vor und beantwortet während des Spiels Fragen zur Lage. Gedacht ist sie für den zweiten Monitor in Microsoft Edge (wegen der natürlichen deutschen Stimmen), bedient wird sie komplett per Tastatur. Oberfläche und Prompt sind deutsch, die Namen von Völkern und Einheiten wahlweise deutsch oder englisch.

Grundsatz: Die Fakten zu den Völkern liefert die App aus den Spieldaten (aoe2techtree), nicht das Gedächtnis des Modells. Das Modell fasst zusammen und leitet daraus den Plan ab (G1).

Der Quelltext steht unter der MIT-Lizenz, das README stellt das Projekt kurz vor (G15).

### 1.2 Ablauf im Spiel
1. **Aufstellung**: Modus → Map → eigene Position (nur 3v3 und 4v4: Flanke oder Pocket) → eigenes Team (das erste Feld bin ich) → Gegner. Tippen, Tab übernimmt den markierten Treffer und springt weiter; die Suche kennt deutsche und englische Namen. Fehlende Angaben stehen im Prompt als „unbekannt“. Alt+N („Neues Spiel“) leert Map, Völker, Antwort und Fragen; Modus und Position bleiben.
2. **Briefing holen** (Strg+Enter): Mit API-Schlüssel ruft die App Claude direkt auf. Sie beginnt vorzulesen, sobald das erste Kapitel fertig ist, die übrigen hängen sich an. Ohne Schlüssel kopiert sie den Prompt: im Chat abschicken, die Antwort ins Feld „Antwort“ einfügen, dann wird sie sofort vorgelesen.
3. **Briefing**: Oben groß steht der KERN mit drei Zeilen (Map, Plan, Achtung), er wird nicht vorgelesen. Darunter die Kapitel: Map (Fakten und Folgerungen, dann „Start:“ mit den Schritten bei Nomad-Start und als letztem Stichpunkt der Erinnerung „Dorfzentrum ohne Pause, Häuser rechtzeitig“) → Mein Volk → Verbündete → Unsere Kombi → Gegner → Gegner-Kombi → Gegner-Erwartung (zuletzt „Wenn …, dann …“). Im 1v1: Map, Mein Volk, Gegner, Matchup, Gegner-Erwartung. Vorgelesen wird Kapitel für Kapitel mit gesprochener Überschrift, vorher ein kurzer Weckton für Funk-Kopfhörer. V pausiert und liest weiter, ←/→ springen, ein Klick auf ein Kapitel liest es (noch einmal), F blendet die Aufstellung aus.
4. **Frage zur Lage**: Enter und tippen oder D und sprechen („Gegner baut viele Ritter“). Die Antwort, höchstens drei Stichpunkte, wird Zeile für Zeile vorgelesen, sobald sie kommt, und steht über dem Briefing; sichtbar sind die drei neuesten, ein Klick auf eine Frage liest ihre Antwort noch einmal. Das Briefing hält dafür an, V liest dort weiter. Ohne Schlüssel kopiert der Knopf den Frage-Prompt für den Chat.
5. **Daten und Map-Karten**: Der Knopf „Daten“ zeigt das Alter der Völkerdaten (grün bis 7 Tage, gelb bis 21, sonst rot) und lädt sie neu (≈ 1 MB), danach erscheint die Liste neuer, entfallener und geänderter Völker. Map-Karten lassen sich unter „Map-Karten“ schreiben, aus einem Map-Skript per Chat erzeugen, exportieren und importieren.
6. **Einstellungen**: Sprache der Namen, „Über mich“ (steht im Prompt, Standard „Gelegenheitsspieler“), Stimme, Sprechtempo, automatisch vorlesen, Claude-API-Schlüssel, Modell (Claude Opus 5.5, Sonnet 5.5 oder Haiku 5.5).

### 1.3 Was im Prompt steht
Der Briefing-Prompt: Rolle und „Über mich“ → SPIEL (Modus, Map mit Typ, Nomad-Start und Startmauern, Position, Teams) → MAP-KARTE (eigene Notizen vor eingebauter Karte, eingebaut ist bisher nur African Clearing; sonst „Keine geprüfte Map-Karte vorhanden.“) → START-VORLAGE (nur bei Nomad-Start) → VÖLKER-FAKTEN → zwölf REGELN → AUSGABEFORMAT. Wortlaut: `tests/golden/prompt_v2_4v4.txt` und `tests/golden/prompt_2v2_arena.txt`.

VÖLKER-FAKTEN je Volk: der offizielle deutsche Völkertext, vorlesbar umgeschrieben (Schrägstrich-Reihen als „a, b und c“, „LP“ als „Lebenspunkte“, Vorzeichen vor Prozentwerten und Rohstoffmengen als „mehr“ und „weniger“); die eigenen Gebäude mit ihrem Hilfetext; und „Aus dem Tech Tree abgeleitet“: was das Volk ersetzt (kein Nachteil, z. B. „Gutshof statt Mühle“), was ihm fehlt (was mindestens 60 % der Völker haben; ganze Linien und ein fehlender Stall gebündelt) und welche selteneren Einheiten und Gebäude es hat (höchstens 40 % der Völker). Auf Land-Maps entfallen Seekriegs-Einträge.

Die Regeln in Kurzform: Völkerfakten nur aus den Daten; Völker ohne Daten nachschlagen oder „(ungeprüft)“; Map-Fakten nur aus Map-Karte und Map-Zeile; Start nur aus der Vorlage; Konter nur mit dem, was das Volk hat; Flanke und Pocket nur ab 3v3; machbar für einen Gelegenheitsspieler; keine Minuten; Deutsch; Stichpunkte im Telegrammstil, keine Wiederholungen, jeder Abschnitt für sich verständlich, keine Quellenverweise und Absicherungen; „Update: …“ für Nachfragen im Chat; alles außer KERN wird vorgelesen.

Der Frage-Prompt hat dieselben Spieldaten (ohne Start-Vorlage) und Regeln, dazu das Briefing, die letzten fünf Fragen samt Antworten und die neue Frage (`tests/golden/prompt_frage_4v4.txt`). Die Verträge mit der Anzeige: §7.4.

### 1.4 Was geprüft ist und was nicht
- Automatische Tests grün am 06.12.2026: 177 Browser-Prüfungen mit nachgebauten Daten, 67 mit echten Daten (aoe2techtree, festes Commit, 56 Völker) samt vier Golden-Files (§8).
- KI-Abruf, Sprachausgabe und Spracherkennung sind nur mit Attrappen getestet.
- Ein echtes Spiel am 05.12.2026, noch mit Kopieren und Einfügen. Rückmeldung des Inhabers: Kopieren und Einfügen zu langsam (E1, gelöst mit T16), die Eingabe der Aufstellung zu langsam (E2, offen, §4.2), und es fehlt eine Frage „Was soll ich in dieser Lage tun?“ (E3, gelöst mit U21 und U22).
- Noch nie im Spiel benutzt: KI direkt mit echtem Schlüssel, Diktieren mit echtem Mikrofon, der Weckton mit dem echten Kopfhörer. Die Sichtprüfungen der Inhalte stehen in §4.1.

### 1.5 Bekannte Grenzen
- Die Aufstellung wird von Hand eingegeben (E2).
- KI direkt: Ob wenig Nachdenken (`effort: low`) gute Briefings liefert und wie lange es bis zum ersten Wort dauert, ist ungeprüft. Der Schlüssel liegt im Klartext im Speicher des Browsers; auf dem eigenen PC ist das in Ordnung.
- Tasten wirken nur, wenn das Fenster der App den Fokus hat: im Spiel erst auf den zweiten Monitor klicken. Diktieren braucht in Edge Internet und die Erlaubnis fürs Mikrofon.
- Der Plan steht nur in der KERN-Zeile „Plan“, und der KERN wird nicht vorgelesen (N1).
- Ob ein Volk eine Einheit hat, die 40 bis 60 % der Völker haben (u. a. Husar, Arbalestenschütze, Handkanonier, Belagerungsramme), steht nicht im Prompt; die Konter-Regel N4 greift dort nicht. Das schließt erst der KONTER-CHECK (§9.6).
- „Fehlt“ und „Seltener“ sind eine Heuristik und können Rauschen liefern (D5). Völkerboni stehen nur als Text im Prompt und werden nicht verrechnet.
- „Ersetzt“ für Einheiten gibt es nur in den sechs geprüften Fällen (N5). Eine neue Ersatz-Linie braucht einen Eintrag in `REPLACED`; bis dahin steht die Standard-Linie unter „Fehlt“ und die eigene unter „Seltener“.
- Eingebaut ist nur eine Map-Karte (African Clearing). Ohne Karte besteht MAP aus einem Stichpunkt mit der Map-Zeile. Startmauern kennt die App für fünf Maps; Map-Liste und Map-Typen sind eine Momentaufnahme (Oktober 2026), nur mit englischen Namen (M8). Eine Start-Vorlage gibt es nur für Nomad-Starts.
- Vorlesbar umgeschrieben werden nur die deutschen Völkertexte. Übrige Pluszeichen bleiben („+2 Sichtweite“ wird „plus 2“).
- Gute Stimmen gibt es nur in Edge, und sie brauchen Internet (T15).
- Antworten werden in der App nicht geprüft, nur von Hand mit `tests/check_answer.py`.

---

## 2. Ziel und Rahmenbedingungen (vom Inhaber)

### 2.1 Gewünschter Inhalt (in den ersten höchstens fünf Minuten verdaulich)
- a) Übersicht über die Map (z. B. „Stein nur am Rand“, „viel Gold in der Mitte, aber viele wilde Tiere“)
- b) Was die gegnerischen Völker gut können und wogegen sie schlecht sind
- c) Dasselbe für das eigene Volk und die Verbündeten
- d) Gute Synergien der Völkerkombinationen, für Verbündete und Gegner
- e) Schwachstellen der Kombinationen, für Verbündete und Gegner
- f) Daraus abgeleitete Strategien, vor allem fürs eigene Team, plus ein kurzes „Worauf man sich beim Gegner einstellen sollte“. Heute: der Plan als KERN-Zeile, die Rolle in MEIN VOLK, der Auslöser für einen Wechsel in GEGNER-ERWARTUNG (U16 bis U18).
- g) Während des Spiels: eine Antwort auf „Was soll ich in dieser Lage tun?“ (G14).

### 2.2 Rahmen
- Gelegenheitsspieler, deshalb **kein Overengineering**.
- **Kein Ingame-Overlay.** Ausgabe auf dem **zweiten Monitor** (später auch Handy) und **auf jeden Fall Audio**.
- **Keine Live-Daten aus dem Spiel** (G3, Fair Play). Die Lage beschreibt der Spieler selbst (G14).
- **Automatische Match-Erkennung** nur, wenn sie kostenlos, zuverlässig und wartbar ist (§4.2).
- Bedienung komplett per **Tastatur**: Auswahllisten mit Suche, Tab übernimmt und springt weiter.
- Bei **1v1 und 2v2 gibt es keine Flanke und keine Pocket**, dort nicht erwähnen.
- Bevorzugte Technik: **C++, Python, Vue.js**, wenn es keinen guten Grund für etwas anderes gibt.
- Hosting lokal oder remote (selbst gehostete Apps auf einem Raspberry Pi mit nginx).

---

## 3. Geltende Entscheidungen

Was hier steht, ist umgesetzt und gilt.

### 3.1 Grundsätzliches

| # | Entscheidung | Grund |
|---|---|---|
| G1 | Völkerfakten kommen aus den Spieldaten, das LLM fasst nur zusammen (Grounding) | Modellwissen zu einzelnen Völkern ist lückenhaft und veraltet: The Last Chieftains (Mapuche, Muisca, Tupi, 17.02.2026), The Viking Sagas (Dänen, Sachsen, Waräger, Wikinger-Rework, 22.09.2026), Balance-Patches. Modelle verwechseln Teamboni, Spezialtechnologien und fehlende Upgrades. |
| G2 | Mit API-Schlüssel fragt die App Claude selbst (T16), ohne Schlüssel wird kopiert und eingefügt | Kopieren war im echten Spiel zu langsam (E1). Ohne Schlüssel bleibt die App ohne Konto und Kosten nutzbar, ein Backend braucht es nicht. |
| G3 | Keine Live-Infos: keine Aufnahme-Datei, kein Speicher, keine API-Daten über den Ladebildschirm hinaus | Fair Play und Einfachheit. Tabu ist alles, was mehr verrät als der Ladebildschirm (z. B. Startpositionen der Gegner, verdeckte Völker). |
| G7 | Abgestufte Ausgabe: KERN mit drei Zeilen groß, Details darunter | In der Dunklen Zeit ist die Aufmerksamkeit knapp. |
| G8 | Audio als Hauptkanal („wie ein Beifahrer bei der Rallye“), über die Web Speech API des Browsers | Zuhören geht beim Bauen, Lesen kaum. |
| G11 | Feld „Über mich“ steht im Prompt, Standard „Gelegenheitsspieler“ | Pläne sollen für den Spieler machbar sein. Ein Tempo lässt sich dort angeben. |
| G12 | Name aoe2briefing (bis 13.12.2026 AIofEmpires); die Speicherschlüssel `aoe2b.*` bleiben, ebenso der Ordnername des Projekts | Beschreibend und in der Community üblich (aoe2techtree, aoe2companion), passt zu den Speicherschlüsseln. „Briefing“ ist enger als der Umfang (Fragen zur Lage, Konter, Trainer). Export-Kennung `app: 'aoe2briefing'`; der Import prüft sie nicht, alte Exporte gehen weiter. |
| G14 | Fragen zur Lage während des Spiels (U21, U22) | Wunsch des Inhabers nach dem ersten echten Spiel (E3). Den Spielzustand nennt der Spieler selbst, so wie er einen Mitspieler fragen würde; G3 gilt weiter. |
| G15 | Öffentliches Repository: `README.md` (knapp, deutsch, Hinweis nach den Game Content Usage Rules) und `LICENSE` (MIT, Inhaber als GitHub-Konto). Die Völkertexte aus dem Spiel in `tests/golden/` und `docs/prompt-v2/` sind von der MIT-Lizenz ausgenommen | Entscheidung des Inhabers (13.12.2026). Die Texte gehören Microsoft. |

### 3.2 Daten

| # | Entscheidung | Grund |
|---|---|---|
| D1 | Datenalter sichtbar: grün ≤ 7 Tage, gelb 8–21, rot > 21 oder keine Daten. Nach jedem Update neue, entfallene und geänderte Völker. Optional automatisch beim Öffnen, wenn älter als 7 Tage (Standard: aus) | Vor jeder Session frische Daten, ohne Pflege. |
| D2 | Quelle aoe2techtree (SiegeEngineers, MIT, aus den Spieldateien erzeugt) über raw.githubusercontent.com, Ersatz aoe2techtree.net | Per Browser abrufbar (CORS), enthält Völkertexte DE/EN und Tech Trees. |
| D3 | Völker, die in der Quelle fehlen könnten (`EXTRA`: Dänen, Sachsen, Waräger), sind wählbar und stehen im Prompt als „KEINE GEPRÜFTEN DATEN“; das Modell soll nachschlagen | Die Quelle hinkt dem Spiel manchmal hinterher. Seit 03.12.2026 enthält sie alle drei (56 Völker); die Liste bleibt als Vorkehrung. |
| D5 | „Fehlt“: Einheiten, Gebäude und Techs, die ≥ 60 % der Völker haben, dieses aber nicht. „Seltener“: Einheiten und Gebäude, die ≤ 40 % haben | Keine gepflegte Liste nötig, passt sich Patches an. Lücke zwischen 40 und 60 %: N4. |
| D6 | Völker der Antike werden ausgefiltert (`era` enthält „antiq“) | Am 03.12.2026 hatten alle 56 Völker `era` = „base“; der Filter greift nicht, schadet aber nicht. |
| D7 | Die drei JSON-Dateien lassen sich von Hand laden; welche `strings.json` welche Sprache ist, erkennt die App am Inhalt | Für Umgebungen ohne Netzzugriff (Claude-Artifact). Die Dateien heißen alle `strings.json`. |
| D9 | Ohne Daten kommen die deutschen Völkernamen aus `FALLBACK` | Notlösung; die Daten überschreiben sie. |
| D10 | Namen stehen in `strings.json` bei `LanguageNameId + 9000` (Einheiten, Gebäude) bzw. `+ 10000` (Techs), einzelne direkt unter der ID; Hilfetexte bei `+ 21000` | Mit echten Daten geprüft am 03.12.2026. |
| D11 | Namen aus den Kurzbeschriftungen zusammenfügen (Kleinbuchstabe nach dem Umbruch = dasselbe Wort, außer der Hilfetext schreibt getrennt), Kürzel über `NAME_FIX` (IDs), ein Name pro Einheit. In Bonustexten nur die Groß- und Kleinschreibung angleichen | Hilfetexte nennen Namen oft gebeugt oder falsch („Schweren Skorpion“, „Elite-Deutschritter“). Betroffen: 10 deutsche und 4 englische Kürzel, dazu die Doppelnamen Flügelhusar, Steppenreiter, Chevalier, Keshig. |
| D12 | Spezialtechnologien: die erste gehört zur Ritterzeit, die zweite zur Imperialzeit (nur bei genau zwei; Namen der Zeitalter aus `age_names`) | `data.json` kennt keine Zeitalter. In den Baumdateien (`data/trees/*.json`, zusammen 5,6 MB) für alle 56 Völker geprüft, deshalb lädt die App sie nicht. |
| D13 | Kleine ID-Tabellen: Ersetztes (`REPLACED`), Bündel bei fehlendem Stall und ganze Linien (`BUNDLES`, `LINES`, gebündelt ab drei fehlenden Stufen), Seekrieg (`NAVAL`) | Nicht allgemein ableitbar, IDs aus den Baumdateien. Ersetzt sind u. a. Gebäude bei Georgiern, Mapuche, Muisca, Tupi, Sizilianern (Donjon statt Türmen samt Turm-Techs), Inka (Siedlung) und Armeniern (Befestigte Kirche, Maultierkarren); die Hunnen brauchen kein Haus („Haus nicht nötig“). Kein Ersatz-Eintrag: Zug-Trébuchet (steht neben der Bombarde, nicht auf dem Platz des Triboks). „Eifer“ ist eine Kloster-Tech. |
| D15 | Der Inka-Nahrungsrabatt von 15/20/25/30 % ist aktuell | Update 177723 hat ihn erhöht, die lokalen Spieltexte stimmen überein. Kein Abgleich-Mechanismus nötig. |
| D16 | Ein Name pro Sache in Bonustexten (`HELP_ALIAS`: „Wehrkirche“ → „Befestigte Kirche“), fehlendes Leerzeichen nach Komma ergänzen. „Infanterieeinheit“ bleibt | Steht so in den Spieldaten. |
| D18 | Datenformat v4 (löst v2, D14, und v3, D17, ab): vorlesbare deutsche Völker- und Gebäudetexte (R3, N8), „Ersetzt“ als `{from[], to[]}` oder `{from[], none}`, ein Ersatz steht nicht noch einmal unter „Seltener“. Daten älterer Formate gelten als „keine Daten“ | Nach einem Formatwechsel zeigt die App „Keine Völkerdaten“; „Jetzt aktualisieren“ kann man so nicht vergessen. |

### 3.3 Map und Start

| # | Entscheidung | Grund |
|---|---|---|
| M1 | Map-Karten: ein kurzer, geprüfter Steckbrief der Map im Prompt | Neue oder rotierende Maps kennt kein Modell zuverlässig. |
| M2 | Eine Map-Karte lässt sich aus einem Map-Skript (.rms) erzeugen: Skript wählen, Prompt im Chat abschicken, Antwort einfügen, speichern | Das Modell fasst nur zusammen, was im Skript steht. Untauglich für große Skripte mit Includes: `Arena.rms` hat 937 KB, Gold und Stein stehen nur in den Includes. |
| M3 | Die Map-Skripte liegen unter `resources/_common/drs/gamedata_x2/` | Geprüft 03.12.2026, Details in §7.7. |
| M4 | Map-Liste fest eingebaut (Ranked-Pools 1v1 und Team laut aoe2-guide, Stand Oktober 2026, plus Klassiker), Freitext erlaubt | Der Pool rotiert. |
| M6 | Export und Import von Map-Karten und Einstellungen als Text, ohne API-Schlüssel | Für ein anderes Gerät und als Sicherung. |
| M10 | Map-Typ (Land, Wasser, Hybrid, unbekannt) und Nomad-Start für alle 51 Maps fest eingebaut (`MAP_INFO`). Map-Zeile z. B. „African Clearing (Land, Nomad-Start)“, Freitext-Maps „Typ unbekannt“ | Typ aus den offiziellen Kurzbeschreibungen (nur gelesen, M9), Nomad-Start aus den Skripten. Die Listen stehen in §7.8. |
| M11 | Eingebaute Map-Karten (`MAP_CARDS`) mit „Fakten“ und „Bewährt“, Kopf „# MAP-KARTE: Name (geprüft)“; Quellen und Prüfdatum nur im Code. Eigene Karten haben Vorrang. Bisher: African Clearing | Tiere aus dem Skript: Klima `PH_AFRICAN`, als Jagd nur Zebras (Strauße gibt es nur im Wüsten-Klima), keine Raubtiere, Nutztiere Schafe oder Ziegen. „+275 Holz, +100 Stein“ stammt aus dem Auftrag (Fandom, nicht abrufbar); das Skript setzt `nomad_resources`. |
| M12 | Ohne Karte steht im Prompt nur „Keine geprüfte Map-Karte vorhanden.“ Regel 3: Map-Fakten nur aus der Karte und der Map-Zeile; ohne Karte besteht MAP aus genau einem Stichpunkt mit den Angaben der Map-Zeile (N2) | Das Modell soll keine Map-Details raten. |
| M13 | Auf Land-Maps entfallen Seekriegs-Einträge aus „Fehlt“, „Seltener“ und „Gebäude“, mit einem Hinweissatz | Bei Hybrid, Wasser und unbekanntem Typ bleibt alles drin. Die offiziellen Bonustexte bleiben unverändert, auch wenn sie Schiffe nennen. |
| N2 | Startmauern in der Map-Zeile, z. B. „Arena (Land, Startmauern: Steinwall ohne Tor)“ | Arena, Fortified Clearing und Fortress: Steinwall; Hill Fort: Befestigter Palisadenwall; Hideout: Palisadenwall. Tore setzt keines der Skripte, Budapest und Lombardia haben keine Startmauern (§7.7). Eine Palisade hält einen Angriff in der Feudalzeit nicht auf, deshalb der Mauertyp. |
| S1 | Start-Vorlagen (`START_TEMPLATES`) als eigener Prompt-Abschnitt. Regel 4 verlangt dieselben Schritte in derselben Reihenfolge; Ortsangaben aus der Map-Karte sind erlaubt | Start-Schritte soll das Modell nicht erfinden. |
| S2 | Eine Vorlage „Nomad“ für alle Nomad-Starts (African Clearing, Land Nomad, Steppe, Nomad) | Die Besonderheiten einer Map stehen in ihrer Karte. |
| S4 | Unter **Start:** nur Schritte, die von der Map abhängen (Nomad: Dorfbewohner finden, zwei bauen das Dorfzentrum, der dritte ein Haus, Nutztiere holen und dabei erkunden), zuletzt immer die Erinnerung „Dorfzentrum ohne Pause, Häuser rechtzeitig“, vom Modell an Boni angepasst (Hunnen). Graupel und Pilgrims: keine Vorlage (Start per Transportschiff). Damit ist auch Z4 entschieden | Eine vorgelesene Build-Order läuft nicht im Takt mit dem Spiel, und neun Schritte merkt sich nach einmal Hören niemand. |

### 3.4 Bedienung, Briefing, Vorlesen

| # | Entscheidung | Grund |
|---|---|---|
| U1 | Tastaturfluss: tippen, Tab oder Enter übernimmt, nächstes Feld; Suche ohne Akzente über deutsche und englische Namen und Aliase | Wunsch des Inhabers. |
| U2 | Die Liste öffnet erst beim Tippen, bei Pfeil runter oder per Klick | Eine sofort offene Liste verdeckt die Felder darunter. |
| U3 | Position (Flanke oder Pocket) nur bei 3v3 und 4v4; die eigenen Felder heißen danach, z. B. „Ich – Flanke“, „Pocket neben mir“, „Flanke (andere Seite)“. Gegnerpositionen werden nicht abgefragt (U4) | Bei 1v1 und 2v2 gibt es keine Positionen; die der Gegner kennt man beim Start nicht. |
| U5 | Dunkles Design (folgt dem System), unser Team blau, Gegner rot | Spielerfarben; zweiter Monitor beim Spielen. |
| U6 | Fokusmodus (F) zeigt nur das Briefing | |
| U7 | Das Briefing wird automatisch vorgelesen, sobald es da ist (abschaltbar). Nach dem Einfügen gibt das Antwortfeld den Fokus ab | Einfügen und Strg+Enter zählen als Nutzeraktion, deshalb erlaubt der Browser die Sprachausgabe. V und die Pfeiltasten wirken sofort. |
| U8 | „Neues Spiel“ leert Map, Völker, Antwort und Fragen, behält Modus und Position, Cursor in die Map | Im Ranked wechselt meist die Map, nicht der Modus. |
| U9 | Hinweis in der Hilfe: das Spiel im randlosen Fenster laufen lassen | Sonst minimiert ein Klick auf den zweiten Monitor das Spiel. |
| U10 | Die Suche findet beide Namen, unabhängig von der gewählten Sprache („C“ wie „K“ bei Cumans und Kumanen) | Englische Oberfläche: §4.3. Maps kennen nur englische Namen (M8). |
| U11 | Antworten knapp, ohne Quellenverweise und Absicherungen; einzige Markierung „(ungeprüft)“ | Dass es Vorschläge einer KI sind, ist bekannt und lenkt nur ab. |
| U15 | Antwortprüfung nur in den Tests (`tests/check_answer.py`) | |
| U16 | Die Antwort besteht aus KERN (nur Anzeige) und Kapiteln, die nacheinander vorgelesen werden | Ersetzt SPRECHTEXT, PLAN und ZEITPLAN (§6); kürzer und ohne Wiederholungen. |
| U17 | Kapitel und Reihenfolge wie in §1.2, Überschriften `## MEIN VOLK`, `## VERBÜNDETE`, `## UNSERE KOMBI`, `## GEGNER-KOMBI`, `## MATCHUP` usw.; gesprochene Überschrift = angezeigter Titel | Nach Seiten gruppiert, jede Kombi direkt nach ihren Völkern. „Kombi“ statt „Boni“, sonst wiederholt das Modell die Völkerboni. |
| U18 | Inhalte ohne Überschneidung: MAP höchstens 4 Stichpunkte, dann **Start:**; MEIN VOLK 3–5 (Stärken, Schwächen, was auf dieser Map, Rolle); je Volk höchstens 3; Kombis nur das Zusammenspiel inklusive Teamboni; GEGNER-ERWARTUNG 3–5 nach Zeitaltern, zuletzt „Wenn …, dann …“ | Jedes Kapitel wird einzeln vorgelesen. |
| U19 | Auswahllisten: Was markiert ist, wird übernommen (Tab, Enter, Klick, Verlassen des Felds), auch im leeren Feld. Ohne Suchtext ist nur der gespeicherte Wert markiert; Pfeil runter beginnt beim ersten Eintrag. Text gelöscht + Tab leert das Feld (Modus und Position behalten ihren Wert). Die Maus färbt einen Eintrag nur hell | Vorher gingen Klicks und Pfeiltasten im leeren Feld verloren. Blau ist immer das, was Tab übernimmt. |
| U20 | Reihenfolge der Aufstellung: Modus → Map → Position → Völker | Der Modus bestimmt die Felder darunter; die Map springt nicht, wenn die Position erscheint. |
| U21 | Frage zur Lage: Feld über dem Briefing (auch im Fokusmodus), Enter hinein, Enter schickt ab. Höchstens drei Stichpunkte, Zeile für Zeile vorgelesen; die drei neuesten sichtbar. Esc schaltet die laufende Antwort stumm. Ohne Schlüssel wird der Frage-Prompt kopiert | Eigener Prompt statt Gesprächsverlauf: geht ohne Verlauf beim Anbieter und in jedem Chat. Regel 11 im Briefing-Prompt („Update: …“) bleibt für den Chat. **Annahme:** Drei Stichpunkte reichen. |
| U22 | Frage diktieren mit D oder dem Knopf „Diktieren“: sprechen, die Frage geht ab, sobald man aufhört; Esc bricht ab | Tippen kostet im Spiel Zeit. Spracherkennung des Browsers (`de-DE`, in Edge ein Onlinedienst von Microsoft); der Knopf erscheint nur, wenn es sie gibt. Vorher hält die Sprachausgabe an, damit sie nicht mitgehört wird. |
| Z1 | Vorlesen in Kapiteln statt Hinweisen zur Spielzeit; keine Spieluhr | Hinweise zu Minuten sind nach ein paar Minuten überholt. |
| Z3 | Keine Minuten- oder Uhrzeitangaben, weder im Prompt noch in der Antwort; Zeitpunkte nur über Zeitalter oder Ereignisse („sobald das zweite Haus steht“) | Minuten ohne Build-Order sind spekulativ und lenken ab. |
| R3 | Vorlesbare Texte: deutsche Völker- und Gebäudetexte ohne Schrägstriche und Abkürzungen (`HELP_SPEAK`, Funktion `slashes`: Reihen werden zu „a, b und c“, „LP“ zu „Lebenspunkte“, „gg.“ zu „gegen“). Die Aufbereitung der Antworten (`speakable`) liest Zahlenreihen, Reihen mit „Feudal-/“ und „X/+1 Y“ mit „und“, sonst „oder“ („Flanke oder Pocket“). Regel 12: alles außer KERN wird vorgelesen | „Feudal-/Ritterzeit“ und „+1 Nahkampf/+1 Durchschlagspanzerung“ wurden mit „oder“ gelesen, „LP“ buchstabiert. Nur die Schreibweise ändert sich, nicht der Inhalt. |
| N8 | Vorzeichen in Worten (Funktion `signs`): Minus vor Prozentwerten und Rohstoffmengen wird „weniger“, Plus „mehr“ oder entfällt, wo „schneller“ es schon sagt; ein Minus vor anderen Zahlen wird „weniger“, in Antworten „minus“. Regel 12 verlangt „mehr“ und „weniger“ | Manche Stimmen überspringen den Halbgeviertstrich, dann kippt die Bedeutung. Alle 135 geänderten Zeilen (51 Völker): `tests/golden/vorzeichen_de.txt`. |
| R5 | Eigene Texte (Karte, Vorlage) nutzen die Wörter des Spiels: „Nutztiere“, „Beerensträucher“, „Küstenfische“, „Wildschweine“ | Ein Begriff für dieselbe Sache. |
| R6 | Gebäudetexte ohne Kosten, Weiterentwicklungen und Platzhalter, mit Schlusspunkt; sonst die offiziellen Texte | Kürzen hieße über 40 Gebäude in zwei Sprachen pflegen. |
| N4 | Zusatz zu Regel 5: Konter nur mit Einheiten und Technologien, die das jeweilige Volk laut VÖLKER-FAKTEN hat | Beispiel: Die Türken haben weder Pikenier noch Hellebardier gegen die Elefanten der Bengalen. Lücke bei 40 bis 60 %: §1.5. |
| N5 | „Ersetzt“ auch für Einheiten-Linien, Schreibweise „Y statt X“: Gepanzerter Elefant und Belagerungselefant statt Rammbock und Sturmbock (Bengalen, Draviden, Gurjara, Hindustaner); Raketenkarren und Schwerer Raketenkarren statt Mange und Onager (Chinesen, Jurchen, Kitan, Koreaner); Champi-Linie statt Milizsoldat-Linie (Inka, Mapuche, Muisca, Tupi); Hei-Guang-Kavallerie statt Ritter und Kavalier (Shu, Wei, Wu); Legionär statt Zweihandschwertkämpfer und Elitekämpfer (Römer); Kriegsstreitwagen statt Skorpion und Schwerer Skorpion (Shu) | Kriterium: selbes Gebäude, selbes Zeitalter, Platz der Standard-Linie, und genau die Völker ohne Standard-Linie haben sie. Nicht genau genug und deshalb ohne Eintrag: Kampfelefant, Steppenlanzenreiter, Feuerlanzenreiter, Adlerkrieger, Janitschar, Condottiero, Zug-Trébuchet. |
| N6 | Kombis im 2v2 mit 1 bis 3 Stichpunkten, ab 3v3 mit 2 bis 4; im 1v1 MATCHUP statt Verbündeten und Kombis, ohne Teamboni-Satz | Im 2v2 stehen beide Völker schon in den Kapiteln davor. „Teamboni“ bleibt in Regel 1, weil ein Teambonus auch im 1v1 für das eigene Volk gilt. |
| N7 | Jeder Abschnitt ist für sich verständlich: keine Verweise wie „siehe oben“, keine Pronomen über Abschnitte hinweg; Namen dürfen sich wiederholen, Inhalte nicht | Kapitel werden einzeln vorgelesen und wiederholt. |

### 3.5 Technik

| # | Entscheidung | Grund |
|---|---|---|
| T2 | Eine Datei, keine Abhängigkeiten außer Google Fonts | Läuft per Doppelklick, über einen einfachen Server, über nginx und als Claude-Artifact. |
| T3 | Speicher: localStorage, alles in try/catch | Pro Browser; die verarbeiteten Daten brauchen ≈ 100–200 KB. |
| T4 | Sprachausgabe in Stücken (≤ 120 Zeichen, einzelne lange Sätze bis 220, möglichst am Komma geteilt), immer nur ein Stück in der Warteschlange; bevorzugt Stimmen mit „Natural“, „Online“ oder „Neural“ im Namen | Chrome bricht lange Äußerungen ab. |
| T5 | Robuster Antwort-Parser: `##`, `###` mit exaktem Namen und fette Überschriften in Großbuchstaben; unbekannte Abschnitte werden angezeigt und vorgelesen; Unterüberschriften und Zwischentitel bleiben im Abschnitt; „Gegner-Kombi“ und „Gegner-Erwartung“ vor „Gegner“ | Chat-Antworten weichen ab; SPRECHTEXT, PLAN oder ZEITPLAN aus alten Antworten sind unbekannte Abschnitte. |
| T6 | Läuft auch als gehostetes Claude-Artifact | Dort sind Abrufe zu anderen Hosts gesperrt: Daten von Hand laden (D7). |
| T7 | Die App liegt direkt im Projektordner, Git-Repository | `CLAUDE.md` liegt im Wurzelverzeichnis. |
| T9 | Weckton (0,7 s) vor einer Ansage, wenn gerade nichts gesprochen wird; die Sprache beginnt erst danach | Das erste Wort wurde verschluckt. **Annahme:** Der Funk-Kopfhörer schläft bei Stille ein; mit dem echten Kopfhörer noch zu bestätigen. |
| T11 | Fällt eine Stimme aus, liest die nächste weiter, mit Meldung. Hinweis auf Edge, wenn es keine „Natural“-Stimme gibt | Vorher blieb es ohne Meldung still. |
| T13 | Pause = abbrechen und Stelle merken; „Weiter“ wiederholt das angefangene Stück | `speechSynthesis.pause()` ist bei manchen Stimmen unzuverlässig. |
| T14 | Testumgebung in `.venv` (nicht im Git), Playwright fest auf 1.61.0 in `tests/requirements.txt` | Jede Playwright-Version verlangt genau eine Chromium-Version. Auf dem Spiel-PC ist `python3` nur der Store-Platzhalter, deshalb der Aufruf über `.venv`. |
| T15 | Microsoft Edge ist der Browser der App | Edge gibt Webseiten Microsofts deutsche Online-Stimmen (z. B. Katja, Conrad), Firefox nur die einfachen Windows-Stimmen, Chrome nur „Google Deutsch“. Ein Add-on erreicht die App in Firefox nicht. Offline liest die nächste Stimme weiter (T11). |
| T16 | **KI direkt**: `fetch` mit Datenstrom (Server-Sent Events) an die Claude API, Kopfzeilen `x-api-key`, `anthropic-version: 2026-10-21` und `anthropic-dangerous-direct-browser-access: true`. Modell wählbar (Opus 5.5 Standard, Sonnet 5.5, Haiku 5.5), `output_config.effort: low`; bei Opus und Sonnet springt bei einer Ablehnung auf dem Server ein anderes Modell ein (`fallbacks: "default"`, Beta `server-side-fallback-2026-07-01`). Das Briefing läuft ins Antwortfeld, vorgelesen wird ab dem ersten fertigen Kapitel. Der feste Teil des Frage-Prompts ist als Zwischenspeicher markiert (`cache_control`). Der Schlüssel liegt unter eigenem Speicherschlüssel und nie im Export. Eigene Eingabe ins Antwortfeld und „Neues Spiel“ brechen einen Abruf ab; Fehler erscheinen als Meldung | Kein SDK, weil die App eine Datei ohne Abhängigkeiten bleibt (T2); mit T8 dann das offizielle SDK. Die Erzeugung ist viel schneller als das Vorlesen, man wartet nur aufs erste Kapitel. **Annahme:** `low` reicht, weil es vor allem ums Zusammenfassen geht. Kosten mit Opus 5.5 grob 6 US-Cent je 4v4-Briefing (≈ 6000 Tokens Prompt) und 1 bis 4 Cent je Frage. |

---

## 4. Offen

### 4.1 Beim nächsten Spieleabend
Vorbereitung:
- Die App in Edge über `http://localhost:8000` öffnen (im Projektordner `.venv/Scripts/python -m http.server 8000`); dort merkt sich Edge die Erlaubnis fürs Mikrofon. Einmal D drücken und erlauben.
- Unter „Einstellungen“ einen Claude-API-Schlüssel eintragen (Claude Console, „API Keys“, Abrechnung nach Verbrauch).
- „Jetzt aktualisieren“, wenn die Daten älter als eine Woche sind. Stimme testen, Funk-Kopfhörer mit Weckton (T9), Spiel im randlosen Fenster (U9).

Notieren:
- Sekunden von Strg+Enter bis zum ersten Wort; ob die Briefings mit `effort: low` gut genug sind, sonst Modell oder Stufe ändern (T16).
- Dauer und Nutzen der Kapitel, was mit → übersprungen oder per Klick wiederholt wurde (R1); ob beim Zuhören der Plan fehlt (N1); Wiederholungen zwischen den Kapiteln; Minuten trotz Z3; Stellen, die schlecht klingen, besonders Zahlen mit „mehr“ und „weniger“ (R3, N8).
- Ob die Konter zum eigenen Volk passen (N4); ob die Start-Schritte und die Erinnerung im Spiel taugen (S4).
- Ob die Antworten auf Fragen passen und kurz genug sind, ob drei Stichpunkte reichen (U21); ob Diktieren im Spiel klappt (U22); ob der Kopfhörer rechtzeitig aufwacht (T9).
- Antworten als Datei sichern und prüfen: `.venv/Scripts/python tests/check_answer.py <datei>`, für Fragen mit `--frage`.

Sichtprüfungen durch den Inhaber (offen seit 04.12.2026):
- Die Golden-Files `tests/golden/prompt_v2_4v4.txt`, `prompt_2v2_arena.txt` und `prompt_frage_4v4.txt`, besonders das Ausgabeformat (U16 bis U18), die Ersetzt-Zeilen (N5), die Konter-Regel (N4) und MAP ohne Karte (N2); dazu `vorzeichen_de.txt` (N8).
- Map-Karte African Clearing (M11), Map-Typen (M10, §7.8), Nomad-Vorlage (S2, S4), „Fehlt“ und „Seltener“ für drei, vier bekannte Völker (D5).

### 4.2 Offene Entscheidungen

| # | Frage | Stand und Empfehlung | Entscheidet |
|---|---|---|---|
| E2 | Die Aufstellung schneller eingeben | Im echten Spiel zu langsam: bis zu neun Felder. Zwei Wege: diktieren (U23) oder abrufen (G4). Bis dahin reicht eine unvollständige Aufstellung, fehlende Völker stehen im Prompt als „unbekannt“. | Inhaber |
| U23 | Modus, Map und Völker diktieren, z. B. „4v4 Arabia, ich Franken Flanke, Briten, Mongolen, Teutonen, Gegner …“ | Wunsch des Inhabers (06.12.2026), „irgendwann“. Vorschlag: dieselbe Spracherkennung wie U22, dann zuerst ein eigener Abgleich mit den vorhandenen Namen und Aliasen (die Suche aus U1: schnell, kostenlos, offline), nur bei Zweifeln Claude mit der Liste der gültigen Namen und einer strukturierten Antwort. Danach stehen die Werte in den Feldern, man kann vor Strg+Enter korrigieren. | Inhaber |
| G4 | Automatische Match-Erkennung | Die offizielle Worlds-Edge-Link-API braucht für laufende Spiele eine Steam-Anmeldung, ist nur von der Community dokumentiert (librematch-Wiki) und muss abgefragt werden → Wartungsrisiko. Zu prüfen: Dienste, die laufende Spiele eines Profils öffentlich zeigen (z. B. aoe2companion): Felder, CORS, Nutzungsbedingungen, und ob sie nur zeigen, was der Ladebildschirm zeigt (G3, keine verdeckten Völker). | Inhaber: ob Claude das untersucht |
| T1 | Vue.js oder weiter Vanilla-JS | Die Logik steckt in reinen Funktionen (§7.2) und lässt sich übernehmen. Empfehlung Claude: für private Nutzung Vue 3 ohne Build-Schritt (ESM vom CDN) zusammen mit dem Konter-Feature; für die Veröffentlichung T8. | Inhaber |
| T8 | Stack für die Veröffentlichung: Vue 3 + TypeScript + Vite als statische App, Daten per nächtlichem Job vorverarbeitet, zunächst ohne Backend | Vorschlag Claude, „klingt gut“. Mit T16 braucht es entweder einen eigenen Schlüssel je Nutzer oder einen Server. | Inhaber |
| – | Neuer Name für „Map-Karte“, z. B. „Map-Steckbrief“ | Doppeldeutig, weil „Karte“ auch „Map“ heißt. Betrifft Oberfläche, Prompt und Tests. | Inhaber |

### 4.3 Ideen und geplante Features
- **Konter-Einheiten** (§9), samt KONTER-CHECK im Prompt; schließt die Lücke aus N4.
- **Englisch** für Oberfläche, Prompt und Parser (U10), mit eigenen Vorlese-Regeln für die englischen Völkertexte; sinnvoll zusammen mit T8.
- **Weitere eingebaute Map-Karten** (Auftrag B3): zuerst Arena, sobald der Entwurf geprüft ist (N3, §5), dann Arabia, Black Forest, Gold Rush, Nomad.
- **Handy-Layout**: auf schmalen Bildschirmen das Briefing zuerst.
- Prompt und Parser nachschärfen, sobald echte Antworten vorliegen.

### 4.4 Veröffentlichung (G13)
Der Quelltext geht als öffentliches Repository auf GitHub, mit README und MIT-Lizenz (G15). Das README ist bewusst knapp, weil sich der Prototyp noch ändert; Einzelheiten stehen nur hier.

Plan des Inhabers für die App: nach einem gelungenen Spiel mit KI direkt und Frage zur Lage zügig veröffentlichen, danach Features nach Rückmeldungen. Voraussetzungen, bevor die App für andere gehostet wird (auch nicht über GitHub Pages):
- Stack (T8), Schriften selbst hosten, Hinweis nach Microsofts Game Content Usage Rules (steht schon im README), MIT-Hinweis für aoe2techtree, Impressum und Datenschutz.
- Map-Texte selbst schreiben, keine offiziellen Kurzbeschreibungen übernehmen (M9): Die Texte gehören Microsoft, und ein Satz pro Map reicht für einen Plan ohnehin nicht.
- API-Schlüssel: jeder Nutzer trägt seinen eigenen ein, oder ein Server übernimmt die Abrufe (T16).
- **Keine Namen von Personen.** In allen Dateien heißt der Projektinhaber „Inhaber“. Vor dem Veröffentlichen `.venv/Scripts/python tests/check_public.py` laufen lassen. Es sucht die Wörter einer privaten Liste in allen Dateien, die veröffentlicht würden, und in der Git-Historie. Die Liste liegt außerhalb des Projekts in `%USERPROFILE%\.aoe2briefing-private` (eine Zeile je Wort) und darf nie ins Projekt.
- **Git-Historie bereinigt** (geprüft am 13.12.2026): `check_public.py` findet auch in der Historie keine Treffer, alle Commits haben als Autor nur das GitHub-Konto mit noreply-Adresse. So bleibt es: keine anderen Autoren-Adressen, vor jedem Push `check_public.py`.

---

## 5. Zurückgestellt

| # | Was | Warum, und wann es wieder aufkommt |
|---|---|---|
| G6 | Statistik und Siegquoten (z. B. `aoe2-guide.vercel.app/data/ranked_data.json`) | Beim Prüfen am 03.12.2026 vom 03.10.2026, Schema undokumentiert, kaum Daten für Team-Kombinationen. Passt nicht zu „statisch und einfach“. |
| D4 | Völkerdaten direkt aus den lokalen Spieldateien lesen (kleines Python-Skript) | Dann wären neue Völker am Tag des Patches da. Die Formate von `civilizations.json` und `CivTechTrees/*.json` sind ungeprüft (§7.7). |
| D8 | Datenspiegel auf dem Raspi: ein nächtlicher Cron holt `data.json` und die strings nach `./data/`, die App lädt zuerst vom selben Server | Automatisiert D1 und löst das Laden auf dem Handy und im Artifact. |
| M7 | Eingebaute Map-Karten aus dem Spielordner: ein Python-Skript entfernt wiederholte Zeilen und ergänzt die Includes, Claude schreibt daraus die Karten, der Inhaber prüft sie | Am 03.12.2026 „gerade nicht nötig“. Nur statische Spieldateien, vereinbar mit G3. |
| M8 | Deutsche Map-Namen aus den Spieldateien in die Auswahlliste | Für alle 51 Maps vorhanden (§7.7); „gerade nicht nötig“. |
| N1 | PLAN als eigenes Kapitel nach MEIN VOLK (vier Stichpunkte „Dunkle Zeit:“ bis „Imperialzeit:“) und KERN vorlesen | Warten, bis ihn beim Zuhören jemand vermisst (§4.1). Falls doch: Regel 10 braucht eine Ausnahme für den KERN (er wiederholt), gesprochener Titel „Kurzfassung.“; der Vertrag ändert sich (Parser, `SEC_ORDER`, `SEC_TITLES`, `check_answer.py`, Beispielantworten, Golden-Files). |
| N3 | Map-Karte Arena | Skript gelesen: Steinwall-Ring (Objekt 117) im Abstand 20 um jeden Spieler einzeln, keine Tore, Hügel am Waldrand. Offen: ob sich die Ringe von Teampartnern berühren und welche Rohstoffe innen liegen. Erst nachdem der Inhaber die korrigierte Karte geprüft hat. |
| R1 | Schalter „nach Map anhalten“, Rest mit V oder → | Nach echten Spielen entscheiden (§4.1); bis dahin mit → überspringen. |
| T12 | Piper (neuronale Offline-Stimme im Browser, ≈ 92 MB) | Die Edge-Stimmen reichen (T15). Vor einer Veröffentlichung die Lizenz von espeak-ng (GPL) prüfen. |
| – | Bessere Stimmen über einen Server | Nur, wenn die Browser-Stimmen nicht reichen. |
| – | „Trainer“ nach dem Spiel: drei Quizfragen zu den Völkern, gegen die man gespielt hat; ggf. Replay-Analyse (wie aoe2coach.net) | Idee. |

---

## 6. Verworfen oder entfallen

| # | Was | Warum |
|---|---|---|
| G5 | Ingame-Overlay | Nicht nötig, der zweite Monitor reicht. |
| G9, G10, T10, U13, Z2 | Hinweise zur Spielzeit (ZEITPLAN mit `MM:SS`), Spieluhr mit Faktor 1,7, „Minute X“ beim Vorlesen, Feld „Mein Tempo“, Einsortieren alter ZEITPLÄNE | Minuten-Hinweise sind nach ein paar Minuten überholt und ohne Build-Order spekulativ (Z1, Z3). Gespeicherte Werte `speed`, `coachVoice`, `feudal` und `castle` werden beim Laden ignoriert. |
| U12, U14 | SPRECHTEXT als gesprochenes Intro mit Zusammenfassung, PLAN mit Zwischentiteln je Zeitalter, Tempo-Zeile (Aufbau nach Prompt v2) | Abgelöst durch Kapitel (U16 bis U18) und Z3. Der SPRECHTEXT hatte nur einen eigenen Inhalt, den Start (jetzt S4). |
| S3 | Start-Vorlage „Standard Land“ (18 Dorfbewohner, Webstuhl, Feudalzeit mit 500 Nahrung) | Siehe S4. Die Schritte stehen in der Git-Historie (`START_TEMPLATES.land` in `index.html`, zuletzt in Commit 2d2917c), falls eine Build-Order zurückkommt. |
| M5 | Ohne Karte darf das Modell die Map beschreiben, wenn es sie sicher kennt | Ersetzt durch M12. |
| R2 | Tempo-Zeile im Prompt mit neuer Aufgabe | Gestrichen mit Z3. |
| R4 | Strauße auf African Clearing | Kein Handlungsbedarf: Das Skript setzt nur Zebras (M11). |
| R7 | „Infanterie“ und „Infanterieeinheit“ angleichen, „flämischer“ | Steht so in den Spieldaten (D16); für die Sprachausgabe ist die Schreibung egal. Möglich wäre „Vieh“ → „Nutztiere“ in `HELP_ALIAS`. |
| D14, D17 | Datenformate v2 und v3 | Abgelöst durch v4 (D18). |

---

## 7. Technik zum Nachschlagen

### 7.1 Starten
- In **Microsoft Edge** öffnen (T15): Rechtsklick auf `index.html` → „Öffnen mit“ → Microsoft Edge, oder im Projektordner `.venv/Scripts/python -m http.server 8000` → `http://localhost:8000` (fürs Diktieren besser, U22), oder per nginx.
- Erster Start: oben „Keine Völkerdaten“ → klicken → „Jetzt aktualisieren“. Ebenso nach einem Wechsel des Datenformats (D18).
- KI direkt: „Einstellungen“ → „Claude-API-Schlüssel“.

### 7.2 Aufbau des Skripts (Abschnitte im `<script>`)
| Abschnitt | Inhalt | Rein (ohne DOM)? |
|---|---|---|
| Konstanten | `SOURCES`, `LS` (Speicherschlüssel), `DEFAULTS`, `MAP_INFO`, `MAPS`, `MAP_CARDS`, `START_TEMPLATES`, `FALLBACK`, `EXTRA`, `MODES`, ID-Tabellen (`NAME_FIX`, `REPLACED`, `BUNDLES`, `LINES`, `NAVAL`) | – |
| Helfer | `norm` (klein, ohne Akzente, ß → ss), `mapKey`, `store` (localStorage mit try/catch), `copyText` (Zwischenablage, Ersatz über execCommand), `andList`, `slashes` (R3), `signs` (N8) | ja |
| Daten | `cleanText`, `joinLabel`, `buildingHelp`, `techAges`, **`processTechtree(data, strs, source)`** (mit `HELP_SPEAK`, `HELP_ALIAS`), `diffData`, `detectLang` | **ja** |
| Zustand | `settings`, `civData`, `cards`, `game` | – |
| Optionen | `civOptions`, `mapOptions`, `ownLabels(n, pos)` | weitgehend |
| Combobox | `makeCombo(root, cfg)`: Auswahlliste für die Tastatur mit ARIA | DOM |
| Aufstellung | `rebuildTeams`, `updateFlags` | DOM |
| Prompt | `promptFacts(withStart)` (SPIEL bis VÖLKER-FAKTEN), `RULE` (gemeinsame Regeln), **`buildPrompt()`**, **`buildAskPrompt(q, hist)`**, `promptWarnings`, `copyPrompt`, `newGame` | Prompts lesen nur Zustand |
| KI direkt | `API`, `sseParser`, `apiError`, **`claude(blocks, {signal, onText})`**, `getBrief`, `fetchBrief`, `queueRender`, `updateMode` (T16) | sseParser: ja |
| Frage zur Lage | `renderAsks`, `ask`, `dictate` (U21, U22) | DOM |
| RMS | **`rmsPrompt(name, txt)`**, `guessMapName` (M2) | ja |
| Antwort | **`parseAnswer`**, `sectionId`, `md` (Mini-Markdown), `renderBrief` (Reihenfolge `SEC_ORDER`, Titel `SEC_TITLES`) | Parser: ja |
| Sprache | `speakable`, `chunks`, `tts` (Weckton, Ausweichstimme) | teils |
| Vorlesen | `reader`: Kapitel, Anhängen während des Datenstroms, Pause und Weiter, Sprünge | DOM |
| Datenstand | `dataAgeDays`, `renderStatus`, `updateOnline`, `loadFiles`, `applyData` | – |
| Dialoge | Map-Karten, Einstellungen, Hilfe, Daten | DOM |

### 7.3 Gespeicherte Daten (localStorage)
- `aoe2b.data.v1` (der Schlüssel bleibt, Inhalt Format 4): `{v:4, source, fetchedAt (ISO), langs:['de','en'], civs:{<Key>:{key, de:{name, help, replaced:[{from[], to[]} | {from[], none}], missing:[{n, sea?, grp?}], rare:[{n, sea?}], buildings:[{n, text, sea?}]}, en:{…}}}}`. `sea` = Seekrieg, `grp` = Bündel, `none` = Text, wenn nichts an die Stelle tritt („nicht nötig“).
- `aoe2b.settings.v1`: `{lang, level, voice, rate, autoSpeak, autoUpdate, model}`; unbekannte ältere Schlüssel werden beim Laden ignoriert und beim nächsten Speichern verworfen.
- `aoe2b.cards.v1`: `{<mapKey>: {name, text, updatedAt}}` (`mapKey` = Name klein, nur a–z0–9).
- `aoe2b.game.v1`: `{map, mode, pos:'flank'|'pocket', own:[civKey|Freitext], enemy:[…]}`; `own[0]` ist immer „Ich“.
- `aoe2b.answer.v1`: die letzte Antwort, eingefügt oder direkt von der KI.
- `aoe2b.apikey.v1`: der Claude-API-Schlüssel (T16), bewusst nicht in `settings`, damit er nie im Export landet.
- `aoe2b.asks.v1`: Fragen zur Lage im laufenden Spiel `[{q, a}]` (U21); „Neues Spiel“ leert sie.

### 7.4 Verträge Prompt ↔ Anzeige
**Beide Seiten immer gemeinsam ändern.**

**Briefing** (`buildPrompt` ↔ `parseAnswer`, `renderBrief`, `reader`, `check_answer.py`). Der Prompt verlangt genau diese Überschriften in dieser Reihenfolge: `## KERN` (drei Zeilen `Map:`, `Plan:`, `Achtung:`, nur Anzeige) · `## MAP` (mit MAP-KARTE höchstens 4 Stichpunkte Fakten und Folgerungen, ohne Karte genau einer mit den Angaben der Map-Zeile; dann der Zwischentitel **Start:** mit den Schritten der START-VORLAGE, falls es eine gibt, und zuletzt der Erinnerung ans Dorfzentrum) · `## MEIN VOLK` (3 bis 5 Stichpunkte) · `## VERBÜNDETE` (### je Volk) · `## UNSERE KOMBI` (2v2: 1 bis 3 Stichpunkte, ab 3v3: 2 bis 4) · `## GEGNER` (### je Volk) · `## GEGNER-KOMBI` (wie UNSERE KOMBI) · `## GEGNER-ERWARTUNG` (zuletzt „Wenn …, dann …“). Im 1v1: KERN, MAP, MEIN VOLK, GEGNER, `## MATCHUP`, GEGNER-ERWARTUNG. Alles andere ist ein unbekannter Abschnitt (T5).

Die Regeln im Briefing-Prompt: 1. Völkerfakten nur aus den Daten; 2. Völker ohne Daten nachschlagen oder „(ungeprüft)“; 3. Map-Fakten nur aus der Karte und der Map-Zeile; 4. Start aus der Vorlage bzw. nur die Erinnerung; 5. allgemeines Wissen erlaubt, Konter nur mit dem, was das Volk hat (N4); 6. Position nur ab 3v3, Teamboni; 7. machbar: ein Hauptplan im KERN, der Wechsel in GEGNER-ERWARTUNG; 8. keine Minuten; 9. Deutsch, Namen wie in den Fakten; 10. Stil: Stichpunkte, keine Wiederholungen auch zwischen Abschnitten, jeder Abschnitt für sich verständlich, keine Quellenverweise, keine Absicherungen; 11. „Update: …“ im Chat; 12. alles außer KERN wird vorgelesen, ohne Plus- und Minuszeichen.

**Frage zur Lage** (`buildAskPrompt` ↔ `renderAsks`, `ask`, `check_answer.py --frage`). Aufbau: Rolle („Das Spiel läuft“) → SPIEL, MAP-KARTE, VÖLKER-FAKTEN wie im Briefing, ohne START-VORLAGE (`promptFacts`) → `# BRIEFING (habe ich zu Spielbeginn gehört)` mit dem Inhalt des Antwortfelds, falls vorhanden → REGELN (Fakten, „(ungeprüft)“, Map, Konter, Position und Teamboni, machbar, keine Minuten, Deutsch, direkt ohne Absicherungen, vorlesbar; Wortlaut aus `RULE`, also gleich wie im Briefing) → `# ANTWORTFORMAT` (höchstens drei Stichpunkte mit je etwa 12 Wörtern, ohne Überschrift; der erste sagt, was ich sofort tue). Bis hier reicht der feste Teil, der während eines Spiels gleich bleibt (Zwischenspeicher, T16). Danach `# BISHERIGE FRAGEN IN DIESEM SPIEL` (die letzten fünf, je „Frage:“, „Antwort:“ und die Stichpunkte) und `# FRAGE`. Die Antwort wird ohne Abschnitte als Markdown angezeigt und ganz vorgelesen (`speakable`).

### 7.5 Vorlesen
- Kapitel sind die angezeigten Abschnitte in Anzeigereihenfolge (U17); der KERN wird nicht vorgelesen. Jedes Kapitel beginnt mit seinem Titel als eigenem Satz („Map.“, „Mein Volk.“, „Gegner-Kombi.“), unbekannte Abschnitte mit ihrer eigenen Überschrift. Ein Klick auf ein Kapitel liest es (noch einmal).
- Die Texte werden in Stücke geteilt (T4), immer nur ein Stück steht in der Warteschlange. Pause = abbrechen und Stelle merken (T13), Weckton vor dem ersten Stück (T9). ← am Anfang eines Kapitels springt zum vorigen.
- Briefing direkt von der KI (T16): Angezeigt werden nur ganze Zeilen. Der zuletzt begonnene Abschnitt ist noch offen und wird erst Kapitel, wenn der nächste beginnt. Neue Kapitel hängen sich an, ohne das Vorlesen zu unterbrechen. Ist alles Vorhandene gesprochen, wartet das Vorlesen („Das nächste Kapitel kommt gleich …“) und macht mit Weckton weiter. Weicht die fertige Antwort von der Reihenfolge ab (unbekannte Abschnitte mitten in der Antwort), beginnt das Vorlesen neu, wie nach dem Einfügen eines neuen Texts.
- Antworten auf Fragen (U21) laufen am Kapitel-Vorlesen vorbei: ganze Zeilen, sobald sie da sind. Das Briefing hält dafür an, V liest dort weiter.
- Anzeige: Zeile mit Kapitel, aktuellem Stück und Aktion, darunter die Kapitel als Knöpfe (erledigt durchgestrichen, das aktuelle hervorgehoben).

### 7.6 Tastenkürzel
Tippen + Tab/Enter (übernehmen und weiter) · Pfeiltasten (in der Liste markieren, Tab/Enter übernimmt; U19) · Esc (Liste schließen, Dialog schließen, Vorlesen und laufende Antwort anhalten, Diktat abbrechen, Fragefeld verlassen) · **Strg+Enter** Briefing holen (mit Schlüssel) oder Prompt kopieren · **Enter** Cursor ins Fragefeld, dort schickt Enter ab · **D** Frage diktieren · **Alt+N** Neues Spiel · **V** Briefing vorlesen, pausieren, weiterlesen · **←/→** voriges oder nächstes Kapitel · **F** Fokusmodus. Einzeltasten wirken nicht in Eingabefeldern und nicht, wenn ein Knopf fokussiert ist. Alle Tasten wirken nur, wenn das Fenster der App den Fokus hat.

### 7.7 Datenquellen
**aoe2techtree** (geprüft per Abruf am 03.12.2026):
- URLs: `https://raw.githubusercontent.com/SiegeEngineers/aoe2techtree/master/data/data.json` (≈ 926 KB), `…/data/locales/de/strings.json` und `…/data/locales/en/strings.json` (≈ 180–220 KB). raw.githubusercontent.com liefert `Access-Control-Allow-Origin: *`; der Abruf klappt über `http://127.0.0.1` und `file://` (Chromium).
- `data.json`, oberste Schlüssel: `age_names`, `civs`, `data` (mit `Building`, `Tech`, `Unit`, `unit_upgrades`), `tech_tree_strings`.
- `civs.<Name>`: `internal_name`, `help_string_id` (Briten: 120150), `name_string_id` (Briten: 10271), `era` (alle „base“), `meta`, `Building[]`, `Tech[]`, `Unit[]` (reine Zahlen-IDs). Return-of-Rome-Völker stehen nicht in `civs`.
- `data.Building|Tech|Unit.<id>`: Einheiten u. a. `LanguageNameId`, `internal_name`, `HP`, `Attack`, `Attacks[{Class,Amount}]`, `Armours[{Class,Amount}]`, `MeleeArmor`, `PierceArmor`, `Range`, `MinRange`, `ReloadTime`, `Speed`, `Cost`, `TrainTime`, `LineOfSight`, `AccuracyPercent`, `BlastWidth`, `Trait`, `ChargeType`; Techs `Cost`, `ID`, `LanguageNameId`, `Repeatable`, `ResearchTime`, `internal_name`. Einheiten haben **kein** `LanguageHelpId`.
- `strings.json`: flaches Objekt `"<id>": "<text>"`, Zeilenumbrüche als `<br>\n`, Überschriften `<b>…</b>`, Aufzählungen `• `. Deutsche Völkertexte mit „Spezialeinheit:“, „Spezialtechnologien:“, „Teambonus:“. Namen bei versetzten IDs (D10). Hilfetexte bei `LanguageNameId + 21000`: vorhanden für 247 von 255 Einheiten, alle 40 Gebäude und alle 201 Techs; sie enthalten Platzhalter (‹cost›, ‹hp› …) und offizielle Konter-Hinweise, deutsch „Außergewöhnlich wirksam gegen …“ und „Schwach gegen …“ (§9).

**Weitere Quellen:**
- Worlds Edge Link API (offiziell, nur von der Community dokumentiert: librematch-Wiki): Lobby-Daten ohne Anmeldung, laufende Spiele nur mit Steam-Authentifizierung, nur Abfragen in Abständen (G4).
- aoe2-guide.vercel.app: Parquet-Rohdaten und `ranked_data.json` (Volk × Map, 1v1-Matrix), zuletzt vom 03.10.2026 (G6).
- AoE Scout, Schlachtsimulator für Einheitenvergleiche: `https://aoescout.com/age-of-empires-2-de/compare/units` (nur verlinken, §9).
- aoe2.ai, Begleiter im Browser mit Gegner-Scouting, Konter-Übersichten und KI-Strategie (Anmeldung nötig): zur Orientierung, keine Datenquelle.
- aoe2coach.net: Replay-Analyse nach dem Spiel, Idee für einen „Trainer“ (§5).

**Lokale Spieldateien** (geprüft 03. und 04.12.2026, nur gelesen):
- Spielordner (Steam-Standard): `…/steamapps/common/AoE2DE/resources/`.
- Map-Skripte: `_common/drs/gamedata_x2/*.rms`, 180 verschiedene Dateien, 31 davon über 150 KB. 41 der 51 Maps der App liegen unter ihrem Namen vor. Nicht unter dem Namen gefunden: Acropolis, Budapest, Golden Pit, Hideout, Hill Fort, Lombardia, MegaRandom, Scandinavia, Steppe, Valley; davon liegen `budapest.rms2`, `hideout.rms2`, `hillfort.rms2` und `lombardia.rms2` vor (Format ungeprüft). Eigene Maps und Mods: `…/random-map-scripts`.
- Startmauern: `includes/walls.inc` setzt bei `WALL_ENABLE` einen Ring aus Steinwall (Objekt 117) um jeden Spieler, ohne Tore; genutzt von `Arena.rms` (Abstand 20) und `fortified_clearing.rms` (Abstand 16). `Fortress.rms` setzt Steinwall selbst (`create_object WALL`). `hillfort.rms2` und `hideout.rms2` setzen Mauern über `GeneratingObjects.inc`: Befestigter Palisadenwall (119) bzw. Palisadenwall (72). Neue Maps mit Mauern brauchen einen Eintrag in `MAP_INFO[…].wall`.
- Größe: `Arena.rms` 937 KB (davon 886 KB `LAND_GENERATION` mit 3774 × `create_land`), `Arabia.rms` 53 KB, `Black_Forest.rms` 46 KB, `Gold_Rush.rms` 23 KB.
- Includes: Die Skripte binden gemeinsame Dateien ein (`#include_drs includes/….inc`). Bei Arena stehen Gold und Stein nur dort (`starting_resources.inc`, `remote_resources.inc`); auch Jagd, Schafe, Raubtiere und Reliquien haben eigene Includes. Der RMS-Prompt der App sieht nur die eine Datei.
- Texte: `de|en/strings/key-value/key-value-strings-utf8.txt`, Zeilen `<id> "<text>"`, in beiden Sprachen dieselben IDs (19 680). Map-Namen für alle 51 Maps deutsch und englisch (z. B. 10878 „Schwarzwald“/„Black Forest“, 10883 „Goldrausch“/„Gold Rush“); manche Namen kommen mehrfach vor, daher über geprüfte IDs zuordnen. Kurzbeschreibungen („<Map> - …“) für 47 der 51 Maps (z. B. 30111 Arena), keine für Alpine Lakes, Hill Fort, Kilimanjaro, Socotra.

### 7.8 Map-Typen und Nomad-Start (`MAP_INFO`, M10)
- Land (27): Acropolis, Arabia, Arena, Atacama, Black Forest, Border Dispute, Budapest, Crownwood, Enclosed, Fortified Clearing, Fortress, Ghost Lake, Glade, Gold Rush, Golden Pit, Graveyards, Haboob, Hideout, Highland, Lombardia, Marketplace, Oasis, Runestones, Valley; mit Nomad-Start African Clearing, Land Nomad, Steppe. Budapest, Fortress, Lombardia und Marketplace haben einen besonderen Start ohne Vorlage.
- Wasser: Baltic, Islands, Migration, Northern Isles, Team Islands.
- Hybrid: Coastal, Coastal Forest, Continental, Four Lakes, Loch Ness, Mediterranean; Graupel und Pilgrims mit Nomad-Start per Transportschiff (keine Vorlage).
- Typ unbekannt: Nomad (Nomad-Start), Alpine Lakes, Hill Fort, Kilimanjaro, Rivers, Scandinavia, Seasons, Socotra, Team Moats, Yucatan. MegaRandom ist ganz zufällig.
- `if NOMAD_START` (Haboob, Enclosed, Marketplace, Northern Isles) ist nur eine Lobby-Option und zählt nicht.

### 7.9 Fallstricke aus der Entwicklung
- **`input.select()` fokussiert in Chrome das Feld.** Ein verzögertes `setTimeout(select)` im focus-Handler führte zu einem Fokus-Pingpong zwischen zwei Feldern und verschluckte bei schnellem Tippen Buchstaben. Lösung: synchron im focus-Handler markieren, bei Mausfokus zusätzlich im mouseup (mit preventDefault).
- **Combobox: Auswahl vor Text prüfen.** Der markierte Eintrag der offenen Liste gewinnt (U19); Tests wählen auch im leeren Feld.
- **`[hidden]` wird von `display:grid/flex` überschrieben** → globale Regel `[hidden]{display:none!important}`.
- **`<fieldset>` mit gefloatetem `<legend>`** schob Grid-Kinder aus dem Layout → `div role="group"`.
- CSS-Klassen der Briefing-Abschnitte haben das Präfix `s-` (sonst Kollision mit `.team`).
- Während des Datenstroms neu zeichnen mit `setTimeout`, nicht `requestAnimationFrame`: Das läuft nicht, wenn das Fenster verdeckt ist.
- Die Zwischenablage unter Windows liefert `\r\n` zurück; Tests, die sie lesen, normalisieren.

### 7.10 Hosting
- Lokal oder Raspi: die Datei ausliefern; die Daten kommen direkt von GitHub.
- Claude-Artifact: dieselbe Datei; Abrufe zu anderen Hosts sind gesperrt → Daten über „Manuell laden“.
- Handy (später): über den Raspi im Heimnetz oder das Artifact. Daten- und Kartenstand pro Gerät, Karten per Export und Import übertragen, oder D8.

---

## 8. Tests

Einrichtung (einmalig) und Aufruf:
```powershell
py -3.13 -m venv .venv
.venv/Scripts/python -m pip install -r tests/requirements.txt
.venv/Scripts/python -m playwright install chromium   # nur, wenn der Browser fehlt
# nach jeder Änderung
.venv/Scripts/python tests/make_fixture.py tests/fix
.venv/Scripts/python tests/run_test.py . tests/fix tests/shots
# mit echten Daten (einmal tests/get_real.py tests/real)
.venv/Scripts/python tests/real_test.py . tests/real tests/shots
```
Unter Linux und macOS `python3 -m venv .venv` und `.venv/bin/python`. Läuft die Ausgabe nicht in ein Konsolenfenster (Git Bash, Pipe), vorher `PYTHONIOENCODING=utf-8` setzen.

- **`tests/make_fixture.py`** erzeugt nachgebaute Daten im geprüften Schema: 12 Völker plus 1 Antike-Volk zum Herausfiltern, Namen mit Umbruch, deutsche Bonustexte mit Schrägstrich-Reihen, „LP“ und Vorzeichen, ein Gebäudetext ohne Schlusspunkt, Sarazenen und Berber mit Elefanten statt Rammbock.
- **`tests/run_test.py`** (Playwright, Chromium; leitet die GitHub-Adressen auf die Testdaten um, blockiert Schriften): **177 Prüfungen** zu Datenverarbeitung und Format v4, Tastaturfluss und Auswahllisten (U19, U20), Prompt-Inhalt für 1v1, 2v2 und 3v3 (Regeln, Map-Zeile mit Typ und Startmauern, Karten, Seekriegs-Filter, Nomad-Vorlage), Map-Karten-Dialog und RMS-Prompt, Parser und Anzeige der Beispielantworten, Antwortprüfung (`check_answer` mit `tests/golden/antwort_4v4.md`, `check_ask`), Neues Spiel, Persistenz, Englisch, manuelles Laden, Altersfarben, Mobilansicht mit 390 px. Mit nachgebauter Speech-API: Weckton, Ausweichstimme, Textaufbereitung (R3, N8), Kapitel mit Pause, Weiter, ←/→ und Klick. Mit nachgebauter Claude API (Datenstrom in Stücken von 31 Bytes, trennt auch Umlaute) und Spracherkennung: Kopfzeilen und Inhalt der Anfrage, Vorlesen beginnt vor dem Ende der Antwort und liest alle Kapitel ohne Lücke und Dopplung, Frage mit festem Teil und Zwischenspeicher, zweite Frage mit unverändertem festem Teil, Diktat mit D, Haiku ohne Ausweichmodell, Fehlermeldungen, Schlüssel nicht im Export. Nicht geprüft: echter Klang, echter Kopfhörer, echte API, echtes Mikrofon.
- **`tests/real_test.py`** mit einem festen Stand von aoe2techtree (Commit in `tests/get_real.py`, Update 188329; `tests/real/` ist nicht im Git): **67 Prüfungen** zu Namen, Ersetzt (samt den sechs Einheiten-Linien aus N5), Gebäuden, Zeitaltern, Bündeln, Seekrieg und den vorlesbaren deutschen Texten aller 56 Völker. Dazu drei Prompts: das 4v4-Beispielspiel (African Clearing: Polen, Mongolen, Portugiesen, Tataren gegen Kitan, Inka, Armenier, Burgunder), das 2v2-Beispielspiel des Nachtrags (Arena: Türken und Birmanen gegen Böhmen und Bengalen) und der Frage-Prompt fürs 4v4-Spiel mit `antwort_4v4.md` als Briefing und einer früheren Frage. Vergleich mit vier Golden-Files in `tests/golden/`: `prompt_v2_4v4.txt`, `prompt_2v2_arena.txt`, `prompt_frage_4v4.txt`, `vorzeichen_de.txt`. Nach gewollten Änderungen `--update-golden` anhängen und die Unterschiede durchsehen. Zur Sichtprüfung schreibt es `real_civs.json` und die Prompts nach `tests/shots/`.
- **`tests/check_answer.py <datei>`** prüft eine Briefing-Antwort auf die Formatregeln (Überschriften, KERN, keine Absicherungen, keine Minuten, Länge der Stichpunkte, vorlesbar, keine Verweise); mit `--frage` eine Antwort auf eine Frage zur Lage.
- **`tests/check_public.py`** vor einer Veröffentlichung (§4.4); kein Teil der normalen Tests, weil die private Liste nur auf dem eigenen PC liegt.

---

## 9. Entwurf: Konter-Einheiten

### 9.1 Ziel
Während des Spiels auf dem zweiten Monitor: **Taste `K` → Einheit tippen** (z. B. „pala“, „elef“, „bombarde“) → in höchstens 3 Sekunden sehen:
- welche Einheiten diese Einheit gut kontern,
- **welche davon mein Volk hat** und in welcher Ausbaustufe,
- was fehlt und was die beste Alternative ist,
- optional: die Version des Gegnervolks (z. B. ohne letzte Ausbaustufe), eine Kurzbegründung („Bonusschaden gegen Kavallerie“, „ohne Gold“).

Rein statisch, offline, ohne LLM; passt zu G3 und läuft auch mitten im Spiel.

### 9.2 User Stories
1. *„Der Gegner baut viel Kavallerie mit schwerer Rüstung, was baue ich mit meinem Volk?“* → Liste mit ✓/◐/✗ für mein Volk.
2. *„Was kontert Elefanten allgemein?“* (ohne Volk) → allgemeine Liste.
3. *„Mein Volk hat keine Bombarde, was nehme ich gegen Türme und Burgen?“* → Alternativen (Rammen, Tribok, Sprengsatz …), wenn verfügbar.
4. *„Wogegen ist meine Einheit gut?“* → Rückwärts-Suche mit denselben Daten.
5. **Briefing:** Der Prompt bekommt einen berechneten Abschnitt **KONTER-CHECK**: Für die Spezialeinheiten und wichtigen Linien der Gegner stehen dort meine verfügbaren Konter. So bleibt das Modell auch bei Kontern an die Daten gebunden.

### 9.3 Mögliche Datenquellen
| Option | Was | Pro | Contra |
|---|---|---|---|
| **A – offizielle Hinweise** | Die Hilfetexte der Einheiten enthalten „Stark gegen … Schwach gegen …“ (Speerkämpfer 26078, Plänkler 26088, Ritter 26068, Husar 26661) | Offiziell, lokalisiert, mit jedem Patch aktuell | Freitext mit Kategorien statt Einheiten („Mounted Units“, „Spearman-line“) → Parser plus Zuordnung Kategorie → Einheitenklassen nötig. |
| **B – berechnet** | Aus `Attacks[{Class,Amount}]` und `Armours[{Class,Amount}]` in `data.json` | Objektiv, patch-sicher, findet automatisch Spezial- und Regionaleinheiten | Basiswerte ohne Schmiede-Upgrades und Völkerboni; Reichweite, Tempo, Flächenschaden, Bekehrung und Kosten fehlen → zur Begründung und Kandidatensuche, nicht als alleiniges Ranking. |
| **C – kuratiert** | `counters.json` mit ca. 30 Linien: harte und weiche Konter plus Notiz | Deckt ab, was die Formel nicht sieht (Mönche gegen Elefanten, Onager gegen Massen von Bogenschützen, Husaren gegen Belagerung und Mönche) | Pflegeaufwand; Erstentwurf per LLM, dann gegen A und B prüfen. |
| **D – LLM** | Frage wie „Was kontert X für mein Volk?“ (heute schon über die Frage zur Lage, U21) | Nuancen, Spielweise | Langsamer als eine Nachschlage-Tabelle. |
| **E – extern** | AoE Scout, aoe2.ai | Fertig | Keine API → nur verlinken („Im Simulator prüfen“). |

**Empfehlung:** A und B als automatische Basis, C als dünne Korrekturschicht, D über die Frage zur Lage, E als Link. A und B bleiben mit dem Daten-Update (D1) aktuell; C braucht es nur dort, wo die Mechanik nicht in Zahlen steckt.

### 9.4 Algorithmus-Skizze
1. **Einheitenlinien** (Basis → Ausbaustufen, z. B. Speerkämpfer → Pikenier → Hellebardier): `data.json` enthält `unit_upgrades` (120 Einträge; laut Stichprobe je verbesserter Einheit die Upgrade-Tech, nicht die Vorstufe). Prüfen, ob sich Linien daraus ableiten lassen, sonst eine kleine `lines.json`. IDs mit echten Daten prüfen (bestätigt: Bogenschütze 4 = „ARCHR“, Husar 441). Spezialeinheiten = Basis + Elite.
2. **Beste verfügbare Stufe pro Volk** = höchste Stufe der Linie in `civs[civ].Unit`. Status ✓ (letzte Stufe), ◐ (niedrigere), ✗ (Linie fehlt).
3. **Schaden** von A auf B: `dmg = max(1, Σ_k max(0, atk_A,k − arm_B,k))` über alle Klassen *k*, die B in seinen Armours hat (Nahkampf und Durchbohrung sind ebenfalls Klassen). Treffer bis zum Tod = `ceil(HP_B / dmg)`, Zeit = Treffer × `ReloadTime_A`.
4. **Rohwert eines Duells** (Sortierhilfe, ausdrücklich „Basiswerte“): `score = (TTK_B→A / TTK_A→B) × (Kosten_B / Kosten_A)`. Kosten = Summe der Rohstoffe; Gold evtl. mit 1,5 gewichtet (**Annahme**, zu diskutieren). Reichweite und Tempo zunächst nicht, stattdessen Hinweise aus A und C.
5. **Kandidaten:** alle Einheiten, die mein Volk bauen kann (ohne Dorfbewohner und Handel; Schiffe nur auf Wasser-Maps; gegen Gebäude die Belagerung). Reihenfolge: offizieller Hinweis (A) > kuratiert (C) > Rohwert (B), höchstens 5.
6. **Begründung** je Kandidat aus B, z. B. „Bonus gegen Kavallerie“. Werte nur anzeigen, wenn sie aus den Daten stammen.
7. **Gegnervolk (optional):** dessen beste Stufe der Ziel-Einheit und, soweit relevant, sein „Fehlt“ (D5).
8. **Fehlt ein Konter (✗):** der nächstbeste Kandidat derselben Rolle (Rollen aus C, z. B. „gegen Gebäude“, „gegen Kavallerie“).

Rüstungs- und Angriffsklassen (Bezeichnungen größtenteils **Annahme** aus Community-Wissen, mit den Daten abgleichen): 1 Infanterie · 3 Durchbohrung · 4 Nahkampf · 5 Kriegselefanten · 8 Kavallerie · 11 Gebäude · 15 Bogenschützen · 16 Schiffe · 17 Rammen · 19 Spezialeinheiten · 20 Belagerung · 21 Standardgebäude · 23 Schießpulver · 25 Mönche · 27 Speerkämpfer · 28 Berittene Bogenschützen · 29 Adlerkrieger · 30 Kamele. Belegt aus den Daten: Der Husar hat Angriff gegen Klasse 25 (passt zu „stark gegen Klostereinheiten“), eine Ritter-Variante (UTKNI) hat Bonus gegen 29 und 21.

### 9.5 Oberfläche (Skizze)
```
Konter   [ pala________ ]   Gegner: [Franken ▾]   Ich: Briten (aus der Aufstellung)
Ziel: Paladin – Gegner hat die volle Linie
Offiziell: stark gegen Infanterie, Fußbogenschützen · schwach gegen Speer-Linie, Kamele, Mönche
 ✓ Hellebardier     Bonus gegen Kavallerie · ohne Gold          [Simulator]
 ◐ Kamelreiter      nur Schwerer Kamelreiter · Bonus gegen Kav.
 ✓ Mönch            Bekehrung (kuratiert)
 ✗ <Spezialeinheit> fehlt → Alternative: …
(Beispielzeilen, keine geprüften Völkerfakten)
```
- Platz: eigener Bereich im Briefing oder Dialog. `K` fokussiert das Feld, Enter wählt, Esc schließt.
- Kleine Aliasliste (DE, EN, Spielerjargon): „pala“, „kamel/camel“, „bbc/bombarde“, „ca/berittene“, „skirm/plänkler“, „halb/helle“, „elef/ele“, „ram“, „treb/tribok“, „mango/onager“ …
- Ziele auch für Gebäude (Turm, Burg) und Schiffe.

### 9.6 Integration ins Briefing (KONTER-CHECK im Prompt)
- Für jedes Gegnervolk: Spezialeinheit(en), „seltene“ Einheiten (D5) und Linien, bei denen es die letzte Stufe hat → je die drei besten Konter aus §9.4 **für mein Volk** (bei Teams optional auch für die Verbündeten).
- Als knappe Liste in den Prompt (Briefing und Frage zur Lage). Neue Regel: „Konter-Empfehlungen nur aus dem KONTER-CHECK oder klar als allgemein kennzeichnen.“ Betroffen sind GEGNER und GEGNER-ERWARTUNG.
- Bis dahin gilt N4. Der KONTER-CHECK schließt auch die Lücke bei Einheiten, die 40 bis 60 % der Völker haben (§1.5).

### 9.7 Reihenfolge und grober Aufwand
1. Datenlage mit echten Daten prüfen: Hilfe-IDs, deutsche „Stark/Schwach“-Formulierung, Klassen-IDs, Linien-IDs – 1–2 h
2. `lines.json` und Verfügbarkeit pro Volk – 2–3 h
3. Option A: Parser und Zuordnung der Kategorien – 2–3 h
4. Option B: Schaden, Bonus, Rohwert – 2 h
5. Oberfläche, Tastatur, Aliase – 2–3 h
6. KONTER-CHECK im Prompt – 1 h
7. Tests (Fixture um Attacks, Armours und Hilfetexte erweitern) – 2 h

### 9.8 Risiken
- Basiswerte ohne Upgrades können im späten Spiel täuschen → überall „Basiswerte“ kennzeichnen; Schmiede-Upgrades evtl. später als einfache Tabelle.
- Völkerboni stehen nur als Text → werden nicht verrechnet (das Modell kann sie im Briefing berücksichtigen).
- Mönch, Flächenschaden, Reichweite sieht die Formel nicht → C.
- Völker, die in der Quelle fehlen (D3): Konter lassen sich nicht berechnen → kennzeichnen.

---

## 10. Arbeitsregeln
- Oberfläche und Prompt derzeit auf Deutsch, Englisch kommt dazu (U10).
- Reine Funktionen (Datenverarbeitung, Prompts, Parser, Konter-Berechnung) ohne DOM-Zugriff halten: testbar und leicht in Vue zu übernehmen.
- Prompt und Anzeige nur gemeinsam ändern (§7.4).
- **Keine Live-Spieldaten** lesen (G3).
- Nach jeder Änderung die Tests laufen lassen (§8). Neue Features bekommen Fixture-Daten und Prüfungen.
- Diese Datei pflegen: Umgesetztes kurz in §1 beschreiben und als Zeile in §3 eintragen (mit Kennung und Grund), Offenes in §4, Zurückgestelltes in §5, Verworfenes in §6. Keine Verlaufsprosa; die Herleitung steht in der Git-Historie.
- **Keine Namen von Personen** in Dateien des Projekts, auch nicht in Commit-Nachrichten. Der Projektinhaber heißt „Inhaber“. Vor einer Veröffentlichung `tests/check_public.py` (§4.4).
