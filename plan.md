# AIofEmpires – Plan und Übergabe

Stand: 03.12.2026 · Prototyp 0.1 · Ziel: am Samstag, 05.12.2026, im echten Spiel nutzbar

Dieses Dokument ist die Grundlage für die Weiterarbeit (z. B. mit Claude Code). Es beschreibt Ziel, Ist-Stand, alle bisherigen Annahmen und Ideen – von Inhaber und von Claude –, welche davon umgesetzt wurden und warum, sowie die nächsten Schritte. §10 ist ein Brainstorm für das nächste Feature „Konter-Einheiten“.

---

## 1. Kurzfassung

- **Was:** Eine Web-App (eine HTML-Datei, kein Build), die vor bzw. in den ersten Minuten eines Spiels von *Age of Empires II: Definitive Edition* ein Briefing liefert: Map, Stärken und Schwächen der Gegner, des eigenen Volks und der Verbündeten, Synergien und Schwachstellen beider Teams, Plan und „Worauf einstellen“.
- **Wie:** Aufstellung per Tastatur eingeben → App baut einen Prompt mit **geprüften Fakten aus den Spieldaten** → Prompt in einen LLM-Chat kopieren → Antwort zurück in die App → Anzeige (2. Monitor) und **Vorlesen** aller Abschnitte außer KERN, Kapitel für Kapitel (Z1).
- **Prinzip:** Das LLM schreibt den Text zusammen und leitet daraus den Plan ab. Die Fakten zu den Völkern liefert die App aus den Spieldaten und nicht das Gedächtnis des Modells.
- **Status:** Prototyp läuft, 100 automatische Browser-Tests grün. Daten-Abruf am 03.12.2026 erstmals mit **echten Daten** geprüft (56 Völker, siehe §4.3 und D10). Offen: ein echtes Spiel mit echter Chat-Antwort.

---

## 2. Ziel und Rahmenbedingungen (von Inhaber)

### 2.1 Gewünschter Inhalt (in den ersten max. 5 Minuten verdaulich)
- a) Übersicht über die Map (z. B. „Stein nur am Rand“, „viel Gold in der Mitte, aber viele wilde Tiere“)
- b) Was die gegnerischen Völker gut können und wogegen sie schlecht sind
- c) Dasselbe für das eigene Volk und die Verbündeten
- d) Gute Synergien der Völkerkombinationen – für Verbündete und Gegner
- e) Schwachstellen der Kombinationen – für Verbündete und Gegner
- f) Daraus abgeleitete Strategien, vor allem fürs eigene Team, plus ein kurzes „Worauf man sich beim Gegner einstellen sollte“

### 2.2 Rahmen
- Inhaber ist **Gelegenheitsspieler** → **kein Overengineering**.
- **Kein Ingame-Overlay** nötig.
- **Keinerlei Live-Informationen**, alles statisch (Map und Völker sind beim Spielstart allen bekannt). „Quasi-Coaching“ zu späteren Spielzeiten ist erwünscht – aber zeitbasiert, nicht auf Basis des Spielzustands.
- **Automatische Match-Erkennung** nur, wenn sie kostenlos, zuverlässig und wartbar ist → vorerst nicht.
- Ausgabe: **zweiter Monitor** (später auch Handy) und **auf jeden Fall Audio**.
- Bedienung komplett per **Tastatur**: Dropdown mit Suche, Tab übernimmt und springt weiter.
- Workflow (Inhaber' Idee, bewusst hemdsärmelig): App erzeugt Prompt → Kopieren in lokalen LLM-Chat → Ergebnis lesen/hören.
- Bei **1v1 und 2v2 gibt es keine Flanke/Pocket** – dort nicht erwähnen.
- Bevorzugte Technik von Inhaber: **C++, Python, Vue.js** (wenn es keinen guten Grund für etwas anderes gibt).
- Hosting: lokal oder remote (Inhaber betreibt bzw. plant selbst gehostete Apps auf einem Raspberry Pi mit nginx).

---

## 3. Entscheidungslog – Annahmen und Ideen

Legende: **übernommen** · **angepasst** · **zurückgestellt** · **verworfen** · **offen**

### 3.1 Grundsätzliches

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| G1 | LLM nur zum Zusammenfassen; Völker-Fakten kommen aus den Spieldaten (Grounding) | Claude | übernommen | Das Wissen eines LLMs ist zu einzelnen Völkern lückenhaft und veraltet: The Last Chieftains (Mapuche, Muisca, Tupi, 17.02.2026) und The Viking Sagas (Dänen, Sachsen, Waräger, Wikinger-Rework, 22.09.2026) liegen nah an bzw. nach dem Wissensstand. Dazu kommen Balance-Patches, und LLMs verwechseln gern Teamboni, Spezialtechnologien und fehlende Upgrades. |
| G2 | Copy-Paste-Workflow statt direkter LLM-API | Inhaber | übernommen | Kein API-Key, kein Backend, sofort nutzbar. Direkte API-Anbindung ist eine spätere Option (§9, P2). |
| G3 | Keine Live-Infos (keine Aufnahme-Datei, kein Speicher, keine API-Daten über den Ladebildschirm hinaus) | Inhaber (+ Claude: Fair-Play-Argument) | übernommen | Einfachheit und Fair Play. Alles, was mehr verrät als der Ladebildschirm (z. B. gegnerische Startpositionen, verdeckte Völker), ist tabu. |
| G4 | Automatische Match-Erkennung über die Worlds-Edge-Link-API | Claude | zurückgestellt | Für laufende Matches ist Steam-Authentifizierung nötig, die API ist inoffiziell dokumentiert (librematch-Wiki) und muss gepollt werden → Wartungsrisiko. Inhaber: nur, wenn kostenlos, zuverlässig und wartbar. Manuelle Eingabe dauert ca. 10 Sekunden. |
| G5 | Ingame-Overlay | Claude (erwähnt) | verworfen | Inhaber: nicht nötig. Zweiter Monitor reicht. |
| G6 | Statistik/Winrates (z. B. `aoe2-guide.vercel.app/data/ranked_data.json` mit Civ-pro-Map-Werten und 1v1-Matrix) | Claude | zurückgestellt | Beim Prüfen am 03.12. war die Datei zuletzt am 03.10.2026 erzeugt (Patch-Stand Juni), das Schema ist nicht dokumentiert, für Team-Kombinationen gibt es kaum Daten. Passt nicht zu „statisch & einfach“. |
| G7 | Abgestufte Ausgabe: zuerst 3 Kernzeilen, Details auf Abruf | Claude | übernommen | In der Dunklen Zeit ist die Aufmerksamkeit knapp. |
| G8 | Audio als Hauptkanal („wie ein Beifahrer bei der Rallye“) | Claude, bestätigt von Inhaber | übernommen | Zuhören geht beim Bauen, Lesen kaum. Umsetzung mit der Web Speech API des Browsers. |
| G9 | Zeitbasierte Hinweise („Quasi-Coaching“) | Inhaber (Wunsch), Claude (Umsetzung) | **entfallen** (Inhaber, 04.12.2026, Z1) | Der Prompt verlangt einen ZEITPLAN mit `MM:SS | Hinweis` (Spielzeit). Die App lässt eine Spieluhr laufen und sagt die Hinweise an. Rein statisch, kein Spielzustand. |
| G10 | Spieluhr läuft mit Faktor 1,7 gegenüber Echtzeit | Claude | **entfallen** mit der Spieluhr (Z1) | **Annahme:** Ranked-Standard „Normal“ = 1,7. Die Uhr im Spiel zeigt Spielzeit. In den Einstellungen änderbar, ±10 s und „Uhr stellen“ zum Korrigieren. |
| G11 | Niveau-/„Über mich“-Feld im Prompt | Claude | übernommen | Pläne sollen für einen Gelegenheitsspieler machbar sein. Standardwert: „Gelegenheitsspieler“. |
| G12 | Name **AIofEmpires** statt „AoE2 Briefing“ | Inhaber (Idee), Claude (Empfehlung) | übernommen | „Briefing“ beschreibt nur die ersten Minuten, geplant sind auch Coaching, Konter und Trainer. Die localStorage-Schlüssel `aoe2b.*` bleiben, damit gespeicherte Daten und Tests weiter funktionieren. |
| G13 | Nach bestandenem Samstag-Test zügig veröffentlichen, danach Features nach Rückmeldungen aus der Öffentlichkeit | Inhaber | übernommen | Voraussetzungen siehe T8. |

### 3.2 Daten

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| D1 | Daten vor jeder Spielsession neu einlesen, später automatisieren; Anzeige, wie alt die Daten sind, mit Warnfarben ab > 1 Woche | Inhaber | übernommen | Schwellen (Claude): grün ≤ 7 Tage, gelb 8–21, rot > 21 oder keine Daten. Nach jedem Update zeigt die App neue, entfallene und geänderte Völker. Optional automatisches Update beim Öffnen, wenn älter als 7 Tage (Standard: aus). |
| D2 | Quelle: aoe2techtree (SiegeEngineers, MIT, aus Spieldateien erzeugt) via raw.githubusercontent.com, Fallback aoe2techtree.net | Claude | übernommen | Einfach, per Browser abrufbar (CORS), enthält Völkertexte DE/EN und Tech Trees. |
| D3 | Quelle kann dem Spiel hinterherhinken | Claude (geprüft) | bekannt | Nachgeprüft am 03.12.2026: **Dänen, Sachsen und Waräger sind inzwischen enthalten** (56 Völker). Die Liste `EXTRA` bleibt als Vorkehrung für künftige Völker: Sie sind wählbar, im Prompt als „KEINE GEPRÜFTEN DATEN“ markiert, und das LLM wird gebeten, per Websuche nachzuschlagen. |
| D4 | Direkt aus den lokalen Spieldateien lesen (immer aktuell) | Claude | zurückgestellt | Formate von `resources/_common/dat/civilizations.json` und `CivTechTrees/*.json` sind nicht geprüft, die Key-Value-Strings schon (§4.4). Später als kleines Python-Skript denkbar (§9, P3). |
| D5 | „Fehlt im Tech Tree“ per Heuristik: Einheiten/Gebäude/Techs, die ≥ 60 % der Völker haben, dieses aber nicht | Claude | übernommen | Keine gepflegte Liste nötig, passt sich Patches an. Dazu „Seltenere Einheiten/Gebäude“ (bei 2 Völkern bis höchstens 40 % aller Völker vorhanden, nur Einheiten und Gebäude). **Mit echten Daten auf unsinnige Einträge prüfen** (§8). |
| D6 | Völker der Antike (Return of Rome) ausfiltern | Claude | übernommen (Annahme) | Filter: `era` enthält „antiq“. Die tatsächlichen `era`-Werte sind ungeprüft. |
| D7 | Manuelles Laden der drei JSON-Dateien als Fallback; Sprache der strings.json wird am Inhalt erkannt | Claude | übernommen | Nötig in Umgebungen ohne Netzzugriff (z. B. als gehostetes Claude-Artifact). Die Dateien heißen alle `strings.json`. |
| D8 | Datenspiegel auf dem Raspi (nächtlicher Cron holt die Dateien, App lädt sie vom selben Server) | Claude | vorgeschlagen (P2) | Löst die Automatisierung aus D1 und das Handy-/Artifact-Problem ohne manuelles Laden. |
| D9 | Deutsche Völkernamen ohne geladene Daten | Claude | übernommen (Notlösung) | Liste `FALLBACK` aus dem Gedächtnis, wird von den echten Daten überschrieben. Für Jurchens/Khitans steht vorerst der englische Name. |
| D10 | Namen stehen in `strings.json` bei `LanguageNameId + 9000` (Einheiten, Gebäude) bzw. `+ 10000` (Techs), einzelne direkt unter der ID | Claude (geprüft) | übernommen | Mit echten Daten waren „Fehlt im Tech Tree“ und „Seltenere Einheiten“ bei allen Völkern leer, weil nur die direkte ID gesucht wurde. Die Testdaten hatten denselben Fehler und bilden jetzt das echte Schema ab. |
| D11 | Namen aus den Kurzbeschriftungen zusammenfügen (Kleinbuchstabe nach dem Umbruch = dasselbe Wort, außer der Hilfetext schreibt getrennt), Rest über die Tabelle `NAME_FIX` (IDs); ein Name pro Einheit | Inhaber (Auftrag A1/A2), Claude | übernommen | Die vollen Namen in den Hilfetexten (`+ 21000`) sind oft gebeugt („Schweren Skorpion“) oder falsch (Deutschritter → „Elite-Deutschritter“) und dienen nur als Hilfe beim Trennen. Mit echten Daten geprüft: 10 deutsche und 4 englische Kürzel brauchen die Tabelle, dazu die Doppelnamen (Flügelhusar, Steppenreiter, Chevalier, Keshig). Bonustexte werden nur in der Groß-/Kleinschreibung angeglichen („geflügelter Husar“). |
| D12 | Zeitalter der Spezialtechnologien: die erste ist Ritterzeit, die zweite Imperialzeit | Inhaber (A6), Claude | übernommen | `data.json` hat keine Zeitalter, die Baumdateien der Quelle (`data/trees/*.json`, zusammen 5,6 MB) schon. Dort am 04.12.2026 für alle 56 Völker geprüft, deshalb lädt die App die Bäume nicht. Greift nur bei genau zwei Spezialtechnologien, die Zeitalter-Namen kommen aus `age_names`. |
| D13 | Ersetzte Gebäude (`REPLACED`), Bündel für fehlenden Stall und ganze Linien (`BUNDLES`, `LINES`), Seekrieg (`NAVAL`) als kleine ID-Tabellen | Inhaber (A3, A4, A7), Claude | übernommen | Nicht allgemein ableitbar, die ID-Listen stammen aus den Baumdateien. Zusätzlich gefunden: Georgier, Mapuche, Muisca, Tupi, Sizilianer (Donjon ersetzt Türme samt Turm-Techs), Hunnen (kein Haus nötig). Nicht als ersetzt gekennzeichnet: Hei-Guang-Kavallerie und Zug-Trébuchet (Wei, Shu, Wu) – laut Baumdateien eigene Einheiten neben Ritter und Tribok. „Eifer“ ist eine Kloster-Tech (Fervor) und gehört nicht ins Stall-Bündel (in Prompt v2 von Hand falsch). Linien werden erst ab drei fehlenden Stufen gebündelt. |
| D14 | Datenformat v2: Einträge mit Seekriegs-Markierung, „Ersetzt“ und „Gebäude“ (Hilfetexte ohne Kosten, Weiterentwicklungen, Platzhalter); Daten im alten Format gelten als „keine Daten“ | Claude | übernommen | Nach dem Update einmal „Jetzt aktualisieren“. Altersanzeige und Warnfarben bleiben unverändert. Die Erklärung der Weide ist in den Spieldaten fast der Feld-Text. |
| D15 | Inka-Nahrungsrabatt 15/20/25/30 % ist aktuell | Inhaber (A8), Claude (geprüft 04.12.2026) | bestätigt | [Update 177723](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-177723/) hat von 5/10/15/20 % erhöht, die lokalen Spieltexte stimmen überein. aoe2insights ist veraltet. Kein Abgleich-Mechanismus nötig. |
| D16 | In Bonustexten ein Name pro Sache (`HELP_ALIAS`: „Wehrkirche“ → „Befestigte Kirche“, nur Armenier) und fehlendes Leerzeichen nach Komma ergänzen (Tataren: „Linie,Steppenlanzenreiter“) | Claude (beim Abgleich mit Prompt v2) | umgesetzt 04.12.2026 | Fällt in A2. „Infanterieeinheit“ (Armenier, Kitan) steht so in den Spieldaten und bleibt; Prompt v2 hatte das von Hand geglättet. Wirkt erst nach „Jetzt aktualisieren“. |

### 3.3 Map

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| M1 | „Map-Karten“: kurze, geprüfte Beschreibung pro Map, im Prompt enthalten | Claude, Inhaber: „gute Idee“ | übernommen | Neue oder rotierende Maps kennt kein Modell zuverlässig. |
| M2 | Map-Karten aus den Map-Skripten (.rms) per LLM erzeugen | Claude | übernommen (halbautomatisch), **für große Skripte untauglich** → M7 | RMS-Datei wählen → App baut einen Prompt → Antwort aus dem Chat einfügen → speichern. Das LLM fasst hier nur zusammen, was im Skript steht. |
| M3 | Speicherort der Skripte: `resources/_common/drs/gamedata_x2/` | Claude | bestätigt 03.12.2026 | Aus der RMS-Doku („GeneratingObjects.inc liegt in gamedata_x2“). Mods/eigene Maps liegen unter `…/random-map-scripts`. Details in §4.4. |
| M4 | Map-Liste fest eingebaut, Freitext erlaubt | Claude | übernommen | Grundlage: Ranked-Pools (1v1 und Team) laut aoe2-guide, Stand Okt. 2026, plus Klassiker. Der Pool rotiert, daher ist Freitext erlaubt. |
| M5 | Ohne Karte: LLM soll die Map nur beschreiben, wenn es sie sicher kennt, und Unsicherheit kennzeichnen | Claude | ersetzt durch M12 (04.12.2026) | |
| M6 | Export/Import der Karten und Einstellungen als Text | Claude | übernommen | Für ein anderes Gerät (Handy) und als Sicherung. |
| M7 | Fertige Map-Karten in die App einbauen. Ein kleines lokales Python-Skript liest den Spielordner, entfernt wiederholte Zeilen und ergänzt die nötigen Include-Dateien; daraus schreibt Claude die Karten, Inhaber prüft sie | Claude | zurückgestellt (Inhaber, 03.12.2026: gerade nicht nötig); **erste Karte von Hand eingebaut** (Prompt v2, 04.12.2026, M11) | Anlass: Für Arena stand im Prompt „Keine geprüfte Map-Karte vorhanden“. Das ist das vorgesehene Verhalten, denn die App liefert keine Karten mit, es gibt nur selbst gespeicherte im Browser. Der Weg über den Dialog (M2) scheitert bei Arena an Größe und fehlenden Includes (§4.4). Nur statische Spieldateien, also vereinbar mit G3. Selbst gespeicherte Karten sollen Vorrang vor eingebauten haben. |
| M8 | Deutsche Map-Namen aus den Spieldateien in die Auswahlliste (Suche in beiden Sprachen, U10) | Claude | zurückgestellt (Inhaber, 03.12.2026: gerade nicht nötig) | Für alle 51 Maps der App vorhanden (§4.4). |
| M9 | Offizielle Kurzbeschreibungen der Maps nicht in die veröffentlichte App übernehmen, sondern eigene Texte schreiben | Claude | vorgeschlagen | Die Texte gehören Microsoft, und ein Satz pro Map reicht für einen Plan ohnehin nicht. |
| M10 | Map-Typ (Land, Wasser, Hybrid, unbekannt) und Nomad-Start für alle 51 Maps der Auswahl fest eingebaut (`MAP_INFO`), Map-Zeile im Prompt z. B. „African Clearing (Land, Nomad-Start)“ | Auftrag Prompt v2 (B4/B5), Claude | umgesetzt 04.12.2026, **Inhaber prüft die Typen** | Typ aus den offiziellen Kurzbeschreibungen (nur gelesen, nicht übernommen, M9), Nomad-Start aus den Skripten (`#define NOMAD_MAP`, `nomad_resources`). Land: 27 Maps, davon Budapest, Fortress, Lombardia, Marketplace mit besonderem Start (keine Start-Vorlage) und African Clearing, Land Nomad, Steppe mit Nomad-Start. Wasser: Baltic, Islands, Migration, Northern Isles, Team Islands. Hybrid: Coastal, Coastal Forest, Continental, Four Lakes, Loch Ness, Mediterranean, dazu Graupel und Pilgrims (Nomad-Start per Transportschiff, keine Vorlage). Typ unbekannt: Nomad (Nomad-Start), Alpine Lakes, Hill Fort, Kilimanjaro, Rivers, Scandinavia, Seasons, Socotra, Team Moats, Yucatan; MegaRandom ganz zufällig. `if NOMAD_START` (Haboob, Enclosed, Marketplace, Northern Isles) ist nur eine Lobby-Option und zählt nicht. Freitext-Maps: „Typ unbekannt“. |
| M11 | Eingebaute Map-Karten (`MAP_CARDS`): Abschnitte „Fakten“ und „Bewährt“, Kopf „# MAP-KARTE: Name (geprüft)“, Quellen und Prüfdatum nur im Code, nicht im Prompt. Erste Karte: African Clearing | Auftrag Prompt v2 (B1/B2) | umgesetzt 04.12.2026, **Inhaber prüft die Karte** | Gegenüber dem Entwurf in Prompt v2 korrigiert nach Skript und Quellen: „offene Fläche“ statt „Savanne“; Jagd: Zebras, zum Locken je nach Spiel Elefanten, Nashörner, Warzen- oder Buschschweine (keine Strauße im Skript); Herdentiere Schafe oder Ziegen; keine Raubtiere; Teichgröße „4 × 4“ weggelassen (nicht belegt); „Guter Platz“ statt „Bester Platz“ (Quellen uneins). Die Zahlen +275 Holz/+100 Stein stammen aus dem Auftrag (Fandom, Abruf gesperrt); das Skript setzt `nomad_resources`. Eigene Karten aus dem Dialog haben Vorrang (Kopf „(eigene Notizen)“). |
| M12 | Ohne Karte steht im Prompt nur „Keine geprüfte Map-Karte vorhanden.“, Regel 3: Map-Fakten nur aus der MAP-KARTE, sonst nur den Map-Typ nennen | Prompt v2 | umgesetzt 04.12.2026 | Ersetzt M5: Das Modell soll keine Map-Details raten. |
| M13 | Auf Land-Maps Seekriegs-Einträge (`sea`) aus „Fehlt“, „Seltener“ und „Gebäude“ weglassen, mit Hinweissatz unter VÖLKER-FAKTEN (A4) | Auftrag Prompt v2 | umgesetzt 04.12.2026 | Nur bei Typ Land; bei Hybrid, Wasser und unbekanntem Typ bleibt alles drin. Die offiziellen Bonustexte bleiben unverändert, auch wenn sie Schiffe nennen (z. B. Armenier: Dromone). |
| S1 | Start-Vorlagen (`START_TEMPLATES`) als eigener Prompt-Abschnitt „# START-VORLAGE: … (geprüft)“ mit nummerierten Schritten; Regel 4 verlangt dieselben Schritte in derselben Reihenfolge, Ortsangaben (Teich, Tiere) aus der MAP-KARTE sind erlaubt | Auftrag Prompt v2 (C1/C2), Claude | umgesetzt 04.12.2026 | Der Satz zu den Ortsangaben ist neu gegenüber Prompt v2: Die Nomad-Vorlage ist allgemein gehalten (S2), die Besonderheiten von African Clearing stehen in der Karte. Ohne Vorlage: kein Abschnitt, Regel 4 verlangt wenige allgemein gültige Schritte, SPRECHTEXT wie bisher („alle konkreten Schritte der ersten fünf Spielminuten“). Regeln werden jetzt fortlaufend nummeriert. |
| S2 | Vorlage „Nomad“ allgemein für alle Nomad-Starts, nicht nur African Clearing | Claude | umgesetzt 04.12.2026, **Inhaber prüft** | Abweichung vom Entwurf in Prompt v2: „Die Dorfbewohner finden“ statt „Alle drei“, „nahe an Nahrung und Holz“ statt „an einem Teich nahe dem Randwald“, „nächste Nahrung“ statt „Uferfische“, „Herdentiere/wehrhafte Tiere“ statt „Ziegen/Elefanten“. Gilt für African Clearing, Land Nomad, Steppe und Nomad. |
| S3 | Vorlage „Standard Land“ (18 Dorfbewohner, Webstuhl, Feudalzeit mit 500 Nahrung), vereinfacht nach ageofempires.substack.com/p/aoe2-scout-rush-guide | Claude | umgesetzt 04.12.2026, **Inhaber prüft** | Gilt für alle Land-Maps ohne besonderen Start. Liquipedia und Windows Central waren nicht abrufbar. Keine Vorlage für Budapest, Fortress, Lombardia, Marketplace (besonderer Start), Graupel, Pilgrims (Transportschiff), Wasser, Hybrid und unbekannten Typ. Auswahl: Karte (`start`) → Map-Eintrag (`start`) → Nomad-Start → Land. |

### 3.4 Bedienung und Darstellung

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| U1 | Tastaturfluss: tippen → Tab/Enter übernimmt den ersten Treffer → nächstes Feld; am Ende „Prompt kopieren“ | Inhaber | übernommen | Suche über deutsche und englische Namen sowie Aliase, ohne Akzente. |
| U2 | Liste öffnet sich nicht beim Tab-Fokus, sondern erst beim Tippen, bei Pfeil runter oder per Mausklick | Claude (aus den Tests) | übernommen | Eine sofort offene Liste überdeckt die Felder darunter. |
| U3 | Flanke/Pocket als Eingabe, nur bei 3v3/4v4 | Claude; Inhaber: „wichtige Info“, Korrektur „bei 1v1/2v2 weglassen“ | angepasst | 3v3: Ich-Flanke → Pocket (Mitte), Flanke (andere Seite); Ich-Pocket → Flanke, Flanke. 4v4: mit „neben mir“/„andere Seite“. Bei 1v1/2v2 verbietet Regel 4 im Prompt die Begriffe. |
| U4 | Gegnerpositionen nicht abfragen | Claude | übernommen | Beim Spielstart unbekannt. |
| U5 | Dunkles Design als Standard, Teamfarben blau (wir) und rot (Gegner) wie die Spielerfarben | Claude | übernommen | Zweiter Monitor beim Spielen. Folgt dem System-Theme, hell ist auch möglich. |
| U6 | Fokusmodus (nur Briefing), Tastenkürzel | Claude | übernommen | Siehe §5.6. |
| U7 | Nach dem Einfügen automatisch vorlesen | Claude | übernommen (abschaltbar) | Einfügen zählt als Nutzeraktion, deshalb erlaubt der Browser die Sprachausgabe. Wird die Antwort erkannt, gibt das Antwortfeld den Fokus ab, damit V und die Pfeiltasten sofort wirken. |
| U8 | „Neues Spiel“ leert Map, Völker und Antwort, behält Modus und Position | Claude | übernommen | Im Ranked ändert sich meist die Map, der Modus nicht. |
| U9 | Hinweis: Spiel im randlosen Fenster laufen lassen | Claude | übernommen (Hilfe-Dialog) | Damit ein Klick auf den 2. Monitor das Spiel nicht minimiert. |
| U10 | App auf Deutsch **und** Englisch; die Auswahllisten finden unabhängig von der gewählten Sprache beide Namen („C“ wie „K“ für Cumans/Kumanen) | Inhaber | übernommen; Oberfläche, Prompt und Parser auf Englisch noch offen | **Völker:** funktioniert bereits (geprüft 03.12.2026 mit echten Daten, in den Tests abgesichert). **Maps:** Die Liste kennt nur englische Namen, „Schwarzwald“ findet Black Forest nicht; die Datenquelle enthält keine Map-Namen. Deutsche Namen stehen in den Spieldateien → M8. Oberfläche, Prompt und Parser auf Englisch zusammen mit der Migration (T8), wenn sie kommt. |
| U11 | Antworten knapp: Stichpunkte, kein „laut <Quelle>“, keine Absicherungen wie „wahrscheinlich“ (auch nicht in GEGNER-ERWARTUNG) | Inhaber | übernommen (Regel 7 im Prompt) | Dass es KI-Vorschläge sind, ist bekannt und lenkt nur ab. Claude: SPRECHTEXT bleibt in kurzen Sätzen, weil er vorgelesen wird; KERN und ZEITPLAN behalten ihr Format für den Parser. Einzige erlaubte Markierung ist „(ungeprüft)“ bei Völkern oder Maps ohne geprüfte Daten. Wirkung mit echten Chat-Antworten noch prüfen. |
| U12 | Keine Dopplung zwischen SPRECHTEXT und frühen Zeitplan-Hinweisen: Die Schritte bis etwa Minute 5 stehen nur im SPRECHTEXT, der ZEITPLAN beginnt frühestens bei 05:00 | Inhaber | übernommen (Prompt); ZEITPLAN-Teil **entfallen** (Z1), Zusammenfassung am Ende des SPRECHTEXTs bleibt | Anlass: African Clearing, der Hinweis bei 01:00 wiederholte den SPRECHTEXT. Claude: Start-Schritte in Reihenfolge und ohne Uhrzeiten, weil das Intro nicht auf der Spieluhr läuft (T13); Zeitplan dafür 5 bis 8 statt 6 bis 10 Zeilen; Inhaber: SPRECHTEXT darf bis zu zwei Minuten dauern (Prompt: 60 bis 120 Sekunden, vorher 90). Zwei Minuten sind bei Faktor 1,7 rund 3:24 Spielzeit, also vor dem ersten Hinweis fertig, wenn das Intro spätestens mit dem Spiel startet. Inhaber: Zwischen Intro und erstem Hinweis steht „Die ersten fünf Minuten deckt das Intro ab.“ (nur Anzeige, sichtbar, sobald SPRECHTEXT und Zeitplan da sind). Inhaber: Der SPRECHTEXT endet mit einer Zusammenfassung der Start-Schritte nach einem klar hörbaren Trennsatz. Claude: fester Satz „Zusammenfassung für die ersten fünf Minuten.“ in eigener Zeile (keine Überschrift, sonst trennt der Parser dort ab), danach höchstens fünf sehr kurze Sätze; die 120 Sekunden gelten einschließlich Zusammenfassung. Der Parser nimmt weiterhin jede Zeit an, frühere Hinweise werden also nicht gefiltert. Wirkung mit echter Chat-Antwort noch prüfen. |
| Z1 | Zeitplan und Spieluhr entfallen. Vorgelesen werden alle Abschnitte außer KERN als Kapitel (SPRECHTEXT zuerst, dann wie angezeigt), jedes mit gesprochener Überschrift; Kapitel laufen nach dem Einfügen automatisch durch. V = Pause/Weiter, ←/→ = voriges/nächstes Kapitel, Klick auf ein Kapitel springt dorthin | Inhaber (04.12.2026: Minuten-Hinweise sind nach ein paar Minuten meist überholt; Audio für alle Abschnitte), Claude (Umsetzung) | umgesetzt 04.12.2026 | Claude: KERN wird nicht vorgelesen (steht groß auf dem Schirm und fasst nur zusammen). Die Wirtschafts-Checks aus dem ZEITPLAN stehen jetzt im PLAN (mindestens zwei Stichpunkte). Neue Prompt-Regel: alles außer KERN wird vorgelesen, also keine Pfeile, Schrägstriche oder Abkürzungen; die Aufbereitung liest trotzdem „10/15/20“ als „10, 15, 20“ und andere Schrägstriche als „oder“. Entfallen: Spieluhr, Faktor-Einstellung, „Uhr stellen“, ±10 s, „Minute X“, Schalter „Zeitplan-Hinweise ansagen“, Hinweis „Die ersten fünf Minuten deckt das Intro ab“, Leertaste. Gespeicherte Einstellungen `speed` und `coachVoice` werden beim Laden verworfen. Ein ZEITPLAN in alten Antworten erscheint als normaler Abschnitt. Weckton und Ausweichstimme bleiben (T9). ← am Anfang eines Kapitels springt zum vorigen, nicht an den Kapitelanfang; jeder Sprung liest sofort weiter. |
| U13 | Mein Tempo: zwei Felder in den Einstellungen (Feudalzeit, Ritterzeit in Spielminuten, Vorgabe 12 und 22), dauerhaft gespeichert, im Prompt als Zeile „Mein Tempo (Spieluhr): Feudalzeit meist bei etwa 12 Minuten, Ritterzeit bei etwa 22 Minuten.“ | Auftrag Prompt v2 (E) | umgesetzt 04.12.2026 | Damit passen die Zeitangaben zu einem Gelegenheitsspieler statt zu Profi-Timings (Regel dazu kommt mit Paket D). Ganze Minuten von 5 bis 90; ungültige Eingaben werden verworfen. „Spieluhr“ meint die Uhr im Spiel. |
| U14 | Prompt nach Prompt v2 (Auftrag D): Kopf ohne „nach Wichtigkeit sortiert“, Tempo-Zeile, Regeln 1–11 wie v2, dazu Regel 12 (alles außer KERN wird vorgelesen); SPRECHTEXT 150 bis 250 Wörter; PLAN mit Zwischentiteln je Zeitalter, Wirtschafts-Checks und **Wechsel und Team:** | Auftrag Prompt v2 (D) | umgesetzt 04.12.2026, **Inhaber sieht den Golden-Prompt durch** | Abweichungen von v2: kein ZEITPLAN (Z1, die Wirtschafts-Checks stehen im PLAN), Regel 4 erlaubt Ortsangaben aus der MAP-KARTE (S1), Karte und Nomad-Vorlage korrigiert (M11, S2), Zeitalter direkt an der Technologie (D12), Gebäudetexte aus den Daten (A5). Varianten: 2v2 ohne Position, mit Teamboni-Satz und **Wechsel und Team:**; 1v1 ohne Teamboni-Satz, „Für das Gegnervolk“, Zwischentitel **Wechsel:**. Golden-File `tests/golden/prompt_v2_4v4.txt` aus echten Daten (festes aoe2techtree-Commit), Ladedatum neutralisiert; nach Änderungen mit `--update-golden` neu schreiben. |
| U15 | Antwortprüfung nur in den Tests (`tests/check_answer.py`, abgeleitet aus `docs/prompt-v2/check_output.py`), nicht in der App | Auftrag Prompt v2 (H), Claude | umgesetzt 04.12.2026 | Ohne ZEITPLAN-Prüfungen; neu: PLAN-Zwischentitel samt „Wechsel: Wenn …, dann …“ und Regel 12 (keine Pfeile, keine Schrägstriche in vorgelesenen Abschnitten). `tests/golden/testlauf_v2.md` ist der Testlauf aus Prompt v2 ohne ZEITPLAN; er besteht alle Prüfungen, und die App erkennt ihn vollständig. Für echte Chat-Antworten (P0-4) von Hand: `.venv/Scripts/python tests/check_answer.py <datei>`. |

### 3.5 Technik

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| T1 | Vue.js | Inhaber (Präferenz) | **offen** | Der Prototyp ist bewusst Vanilla-JS in einer Datei: In Claudes Umgebung war keine Vue-Kopie verfügbar (kein Netz), und so ließ er sich vollständig im Browser testen. Die Logik steckt in reinen Funktionen (§5.2) und lässt sich direkt übernehmen. **Empfehlung:** Mit dem Konter-Feature auf Vue 3 ohne Build-Schritt (ESM vom CDN, ein paar Dateien) umsteigen; Vite erst, wenn es wirklich größer wird. Inhaber entscheidet. |
| T2 | Single File, keine Abhängigkeiten außer Google Fonts | Claude | übernommen | Läuft per Doppelklick (file://), über `python3 -m http.server`, über nginx und als Claude-Artifact. |
| T3 | Speicherung in localStorage | Claude | übernommen | Pro Browser. Größe ca. 100–200 KB für die verarbeiteten Daten. Alles in try/catch. |
| T4 | Sprachausgabe: Text in Stücke ≤ 220 Zeichen teilen, längere Sätze möglichst am Komma | Claude | übernommen | Chrome bricht lange Äußerungen teils ab. Bevorzugt werden deutsche Stimmen mit „Natural/Online/Neural“ im Namen (in Edge meist besser als in Chrome). |
| T5 | Robuster Antwort-Parser | Claude | übernommen | Erkennt `##`, `###` mit exaktem Abschnittsnamen und **fette** Überschriften; Unbekannte Abschnitte (z. B. ein alter ZEITPLAN) werden angezeigt und vorgelesen. Unterüberschriften wie „### Gegner 1: Mongolen“ bleiben im Abschnitt. |
| T6 | Gehostetes Claude-Artifact zusätzlich zur Datei | Claude | übernommen | Remote-Zugriff. **Einschränkung:** dort sind Abrufe zu anderen Hosts blockiert → Daten nur manuell ladbar, Speicher pro Browser. |
| T7 | App liegt direkt im Projektordner, Unterordner `aoe2-briefing/` aufgelöst, Git-Repository angelegt | Claude, bestätigt von Inhaber | übernommen | `CLAUDE.md` liegt damit im Wurzelverzeichnis. |
| T8 | Stack für die Veröffentlichung: Vue 3 + TypeScript + Vite als statische App, Daten per nächtlichem Job vorverarbeitet, zunächst ohne Backend | Claude | vorgeschlagen (Inhaber: klingt gut, bleibt vorerst Vorschlag) | Umstieg erst nach dem Samstag-Test. Bei Zustimmung ersetzt das die Empfehlung „ohne Build-Schritt“ aus T1 – die galt für rein private Nutzung. Vor der Veröffentlichung: Schriften selbst hosten, Hinweis nach Microsofts Game Content Usage Rules, MIT-Hinweis für aoe2techtree, Impressum/Datenschutz klären. |
| T9 | Weckton (0,7 s) vor jeder Ansage, wenn gerade nichts gesprochen wird; die Sprache beginnt erst danach | Claude (Vorschlag), Inhaber (bestätigt) | übernommen | Das erste Wort wurde verschluckt („Bewohner“ statt „Dorfbewohner“). Die Stimme selbst liefert den Anfang vollständig (geprüft mit Hedda als Datei). **Annahme:** Der Funk-Kopfhörer schläft bei Stille ein. Mit echtem Kopfhörer noch zu bestätigen. |
| T10 | Zeitplan-Hinweise beginnen mit „Minute X“, nur im Ton, nicht in der Anzeige | Inhaber | **entfallen** (Z1) | Claude: X ist die volle Spielminute des Hinweises (10:30 → „Minute 10“), eigene Äußerung, damit „5.“ nicht als „fünfte“ gelesen wird. Das Briefing (SPRECHTEXT) bekommt keine Minute, „Stimme testen“ sagt zur Probe „Minute 8“. |
| T11 | Fällt eine Stimme aus, liest die nächste verfügbare weiter (mit Meldung); Hinweis in den Einstellungen, wenn es keine „Natural“-Stimme gibt | Claude (Vorschlag), Inhaber (bestätigt) | übernommen | Vorher blieb es ohne Meldung still. Greift nur, wenn der Browser den Fehler meldet oder offline ist. |
| T12 | Piper (neuronale Stimme im Browser, offline) als Alternative zur Web Speech API | Claude | zurückgestellt | Ca. 92 MB einmaliger Download und neue Abhängigkeit (gegen T2). Erst, wenn Edge-Stimmen nicht reichen. Vor einer Veröffentlichung Lizenz von espeak-ng (GPL) prüfen. |
| T13 | SPRECHTEXT als Zeile „Intro“ über dem Zeitplan, mit Vorlesen/Pause/Weiter (Zeile, Knopf oben und V). Wird ein Zeitplan-Hinweis fällig, pausiert das Intro, der Hinweis kommt, danach geht es weiter | Inhaber (Idee: Intro-Kapitel, Pause bei Hinweisen), Claude (Umsetzung) | übernommen, **auf alle Abschnitte erweitert** (Z1); Zeitplan-Teil entfallen | Claude: Das Intro läuft **nicht** auf der Spieluhr. So ist es schon im Ladebildschirm hörbar, und eine Sprechpause verstellt die Uhr nicht. Der laufende Satz wird noch beendet (Stücke ≤ 120 Zeichen, einzelne lange Sätze bis 220), dadurch wird kein Wort abgeschnitten. Pause = abbrechen und Stelle merken, weil `speechSynthesis.pause()` bei manchen Stimmen unzuverlässig ist; „Weiter“ wiederholt das angefangene Stück. Prompt und Parser unverändert. |
| T14 | Testumgebung in `.venv` (nicht im Git), Playwright fest auf 1.61.0 in `tests/requirements.txt` | Inhaber (Idee), Claude (Umsetzung) | übernommen | Die App selbst braucht weiter nichts davon (T2). Feste Version, weil jede Playwright-Version genau eine Chromium-Version verlangt; 1.61.0 passt zur installierten (1228). Auf Inhaber’ PC ist `python3` nur der Store-Platzhalter, deshalb der Aufruf über `.venv`. |

---

## 4. Datenquellen – was geprüft ist und was angenommen

### 4.1 aoe2techtree (geprüft am 03.12.2026 per Abruf)
- URLs:
  - `https://raw.githubusercontent.com/SiegeEngineers/aoe2techtree/master/data/data.json` (≈ 926 KB)
  - `…/data/locales/de/strings.json`, `…/data/locales/en/strings.json` (≈ 180–220 KB)
- `data.json` – oberste Schlüssel: `age_names`, `civs`, `data`, `tech_tree_strings`. `data` enthält `Building`, `Tech`, `Unit` und `unit_upgrades`.
- `civs.<Name>`: `internal_name`, `help_string_id` (Briten: 120150), `name_string_id` (Briten: 10271), `era` (z. B. „base“), `meta`, `Building[]`, `Tech[]`, `Unit[]` (reine Zahlen-IDs).
- `data.Building|Tech|Unit.<id>`:
  - Einheiten u. a. `LanguageNameId`, `internal_name`, `HP`, `Attack`, `Attacks[{Class,Amount}]`, `Armours[{Class,Amount}]`, `MeleeArmor`, `PierceArmor`, `Range`, `MinRange`, `ReloadTime`, `Speed`, `Cost`, `TrainTime`, `LineOfSight`, `AccuracyPercent`, `BlastWidth`, `Trait`, `ChargeType` …
  - Techs: `Cost`, `ID`, `LanguageNameId`, `Repeatable`, `ResearchTime`, `internal_name`
  - **Kein** `LanguageHelpId` in den Einheiten.
- `strings.json`: flaches Objekt `"<id>": "<text>"`. Zeilenumbrüche als `<br>\n`, Überschriften `<b>…</b>`, Aufzählungen `• `.
  - Deutsche Völkertexte mit „Spezialeinheit:“, „Spezialtechnologien:“, „Teambonus:“.
  - Einheiten-Hilfetexte enthalten Platzhalter (‹cost›, ‹hp› …) und **offizielle Konter-Hinweise** (siehe §10).

### 4.2 Weitere
- **Worlds Edge Link API** (offiziell, aber nur von der Community dokumentiert: librematch-Wiki): Lobby-Daten ohne Login, laufende Matches nur mit Steam-Authentifizierung, nur Polling. → G4.
- **aoe2-guide.vercel.app**: Parquet-Rohdaten und `ranked_data.json` (Civ × Map, 1v1-Matrix). Am 03.12. zuletzt am 03.10.2026 erzeugt. → G6.
- **AoE Scout** – Schlachtsimulator für Einheitenvergleiche: `https://aoescout.com/age-of-empires-2-de/compare/units` (nur verlinken). → §10.
- **aoe2.ai** – Browser-Begleiter mit Gegner-Scouting, Konter-Übersichten und KI-Strategie (Login nötig). Zur Orientierung, nicht als Datenquelle.
- **aoe2coach.net** – Replay-Analyse nach dem Spiel (kein Live-Tool). Idee für einen späteren „Trainer“-Teil.

### 4.3 Ungeprüfte Annahmen (bitte mit echten Daten bestätigen)
1. ~~`era`-Werte~~ **Geprüft 03.12.2026:** Alle 56 Völker haben `era` = „base“, Return-of-Rome-Völker stehen nicht in `civs`. Der Filter (D6) greift derzeit nicht, schadet aber nicht.
2. ~~ID existiert direkt in beiden strings-Dateien~~ **Widerlegt 03.12.2026:** `LanguageNameId` ist immer vorhanden, die Namen stehen aber meist bei einer versetzten ID → D10.
3. **Bestätigt 03.12.2026:** raw.githubusercontent.com liefert `Access-Control-Allow-Origin: *`. Der Abruf klappt über http://127.0.0.1 und über file:// (Chromium).
4. Spielgeschwindigkeit 1,7 (G10).
5. **Bestätigt 03.12.2026:** RMS-Pfad (M3), siehe §4.4.
6. **Weitgehend bestätigt 03.12.2026:** Hilfetext-ID = `LanguageNameId + 21000` – vorhanden für 247 von 255 Einheiten, alle 40 Gebäude und alle 201 Techs. Geprüft ist das Vorhandensein der IDs, inhaltlich nur der Husar (5661 → 26661). Deutsche Formulierung dort: „Außergewöhnlich wirksam gegen …“ / „Schwach gegen …“.

### 4.4 Lokale Spieldateien (geprüft am 03.12.2026, nur gelesen)
- Spielordner (Steam-Standard): `…/steamapps/common/AoE2DE/resources/`
- **Map-Skripte:** `_common/drs/gamedata_x2/*.rms`, 180 verschiedene Dateien, 31 davon über 150 KB. 41 der 51 Maps der App sind unter ihrem Namen vorhanden. Nicht unter dem Namen gefunden: Acropolis, Budapest, Golden Pit, Hideout, Hill Fort, Lombardia, MegaRandom, Scandinavia, Steppe, Valley (andere Dateinamen noch nicht geprüft).
- **Größe:** `Arena.rms` 937 KB (davon 886 KB `LAND_GENERATION` mit 3774 × `create_land`), `Arabia.rms` 53 KB, `Black_Forest.rms` 46 KB, `Gold_Rush.rms` 23 KB.
- **Includes:** Die Skripte binden gemeinsame Dateien ein (`#include_drs includes/….inc`). Bei Arena stehen Gold und Stein nur dort (`starting_resources.inc`, `remote_resources.inc`), nicht im Skript selbst. Auch Jagd, Schafe, Raubtiere und Reliquien haben eigene Includes. Der RMS-Prompt der App sieht nur die eine Datei.
- **Texte:** `de|en/strings/key-value/key-value-strings-utf8.txt`, Zeilen `<id> "<text>"`, in beiden Sprachen dieselben IDs (19 680).
  - Map-Namen: für alle 51 Maps der App deutsch und englisch, z. B. 10878 „Schwarzwald“/„Black Forest“, 10883 „Goldrausch“/„Gold Rush“. Manche Namen kommen mehrfach vor („Fortress“ ist z. B. auch der Name 5187/14187), daher über geprüfte IDs zuordnen.
  - Kurzbeschreibungen (ein Satz, „<Map> - …“) für 47 der 51 Maps, z. B. 30111 Arena. Keine gefunden für Alpine Lakes, Hill Fort, Kilimanjaro, Socotra.

---

## 5. Ist-Stand: index.html (Prototyp 0.1)

### 5.1 Starten
- Doppelklick auf `index.html` (Chrome/Edge), **oder** im Ordner `python3 -m http.server 8000` → `http://localhost:8000`, **oder** per nginx ausliefern (Raspi).
- Erster Start: oben „Keine Völkerdaten“ → klicken → „Jetzt aktualisieren“.

### 5.2 Aufbau des Skripts (Abschnitte im `<script>`)
| Abschnitt | Inhalt | Rein (ohne DOM)? |
|---|---|---|
| Konstanten | `SOURCES`, `LS` (localStorage-Schlüssel), `DEFAULTS`, `MAPS`, `FALLBACK`, `EXTRA`, `MODES` | – |
| Helfer | `norm` (klein, ohne Akzente, ß→ss), `mapKey`, `store` (localStorage mit try/catch), `fmt`, `copyText` (Clipboard + execCommand-Fallback) | ja |
| Daten | `cleanText`, `cleanName`, **`processTechtree(data, strs, source)`**, `diffData`, `detectLang` | **ja** |
| Zustand | `settings`, `civData`, `cards`, `game` | – |
| Optionen | `civOptions`, `mapOptions`, `ownLabels(n, pos)` | weitgehend |
| Combobox | `makeCombo(root, cfg)` – Tastatur-Combobox mit ARIA | DOM |
| Aufstellung | `rebuildTeams`, `updateFlags` | DOM |
| Prompt | **`buildPrompt()`**, `promptWarnings`, `copyPrompt`, `newGame` | buildPrompt liest nur Zustand |
| RMS | **`rmsPrompt(name, txt)`**, `guessMapName` | ja |
| Antwort | **`parseAnswer`**, **`parseTimeline`**, `md` (Mini-Markdown), `renderBrief` | Parser: ja |
| Sprache | `speakable`, `chunks`, `tts`, `intro` (SPRECHTEXT abspielen, pausieren, fortsetzen) | teils |
| Vorlesen | `reader` (Kapitel, Pause/Weiter, Sprünge) | DOM |
| Datenstand | `dataAgeDays`, `renderStatus`, `updateOnline`, `loadFiles`, `applyData` | – |
| Dialoge | Map-Karten, Einstellungen, Hilfe, Daten | DOM |

### 5.3 Gespeicherte Daten (localStorage)
- `aoe2b.data.v1` (Schlüssel bleibt, Inhalt Format 2): `{v:2, source, fetchedAt (ISO), langs:['de','en'], civs:{<Key>:{key, de:{name, help, replaced:[{from[], to}], missing:[{n, sea?, grp?}], rare:[{n, sea?}], buildings:[{n, text, sea?}]}, en:{…}}}}` – `sea` = Seekrieg, `grp` = Bündel (D13, D14)
- `aoe2b.settings.v1`: `{lang, level, voice, rate, autoSpeak, autoUpdate, feudal, castle}`
- `aoe2b.cards.v1`: `{<mapKey>: {name, text, updatedAt}}` (`mapKey` = Name klein, nur a–z0–9)
- `aoe2b.game.v1`: `{map, mode, pos:'flank'|'pocket', own:[civKey|Freitext], enemy:[…]}` – `own[0]` ist immer „Ich“
- `aoe2b.answer.v1`: letzte eingefügte Antwort

### 5.4 Prompt ↔ Parser – der „Vertrag“
**Beides immer gemeinsam ändern.** Der Prompt verlangt genau diese Überschriften in dieser Reihenfolge:

`## SPRECHTEXT` (150 bis 250 Wörter, enthält die Schritte der START-VORLAGE bzw. der ersten fünf Spielminuten und endet mit „Zusammenfassung für die ersten fünf Minuten.“ samt Kurzfassung, U12) · `## KERN` (3 Zeilen `Map:`, `Plan:`, `Achtung:`) · `## MAP` · `## GEGNER` (### pro Volk) · `## MEIN TEAM` · `## SYNERGIEN UND SCHWACHSTELLEN` · `## PLAN` (fette Zwischentitel je Zeitalter und **Wechsel und Team:**, im Parser normaler Text) · `## GEGNER-ERWARTUNG`. Kein ZEITPLAN mehr (Z1).

Weitere Teile des Prompts: Rolle und Niveau → SPIEL (Modus, Map, Position, Teams) → MAP-KARTE → VÖLKER-FAKTEN (Hilfetext + „Aus dem Tech Tree abgeleitet“) → REGELN (1. Fakten nur aus den Daten; 2. ohne Daten nachschlagen oder mit „(ungeprüft)“ markieren; 3. allgemeines Wissen erlaubt; 4. Flanke/Pocket nur im Teamspiel; 5. machbar für das Niveau; 6. Deutsch, keine Tabellen/Codeblöcke; 7. Stil: Stichpunkte, keine Quellenverweise, keine Absicherungen – siehe U11) → AUSGABEFORMAT. Bei 1v1 sind einzelne Abschnitte anders formuliert („Das Matchup …“).

### 5.5 Vorlesen (Kapitel)
- Kapitel = SPRECHTEXT, dann die angezeigten Abschnitte in Anzeigereihenfolge; KERN wird nicht vorgelesen. Jedes Kapitel beginnt mit seiner Überschrift als eigenem Satz („Map.“, „Gegner.“ …), der SPRECHTEXT ohne Überschrift.
- Die Texte werden in Stücke ≤ 120 Zeichen geteilt (einzelne lange Sätze bis 220), immer nur ein Stück steht in der Warteschlange. Pause = abbrechen und Stelle merken (T13), Weckton vor dem ersten Stück (T9).
- Anzeige: Zeile mit Kapitel, aktuellem Stück und Aktion, darunter die Kapitel als Knöpfe (erledigt durchgestrichen, aktuelles hervorgehoben).

### 5.6 Tastenkürzel
Tippen + Tab/Enter (übernehmen und weiter) · Pfeiltasten (in der Liste wählen) · Esc (Liste schließen/zurücksetzen, Dialog schließen, Vorlesen anhalten) · **Strg+Enter** Prompt kopieren · **Alt+N** Neues Spiel · **V** Briefing vorlesen/pausieren/weiterlesen · **←/→** voriges/nächstes Kapitel · **F** Fokusmodus. Einzeltasten wirken nicht in Eingabefeldern und nicht, wenn ein Knopf fokussiert ist.

### 5.7 Bekannte Grenzen des Prototyps
- Die automatischen Tests nutzen nachgebaute Daten. Mit echten Daten wurde bisher nur der Abruf samt Listen einmalig geprüft (03.12.2026).
- Die Heuristik für fehlende Upgrades kann bei echten Daten Rauschen liefern (z. B. versteckte Techs, die die meisten Völker „haben“).
- Völkerboni (z. B. „+20 % TP“) stehen nur als Text im Prompt, sie werden nicht verrechnet.
- Map-Liste ist eine Momentaufnahme und kennt nur englische Namen (M8).
- Nur eine eingebaute Map-Karte (African Clearing, M11). Ohne Karte enthält der Prompt nur den Hinweis „Keine geprüfte Map-Karte vorhanden.“ (M12). Map-Typen sind eine Momentaufnahme (M10).
- In Chrome unter Linux gibt es teils keine deutschen Stimmen. Unter Windows sind sie vorhanden (Edge: „Natural“-Stimmen).

---

## 6. Erfahrungen aus der Entwicklung (Fallstricke)
- **`input.select()` fokussiert in Chrome das Feld.** Ein verzögertes `setTimeout(select)` im focus-Handler führte zu einem Fokus-Pingpong zwischen zwei Feldern und verschluckte bei schnellem Tippen Buchstaben. Lösung: synchron im focus-Handler markieren, bei Mausfokus zusätzlich im mouseup (mit preventDefault).
- **`[hidden]` wird von `display:grid/flex` überschrieben** → globale Regel `[hidden]{display:none!important}`.
- **`<fieldset>` mit gefloatetem `<legend>`** schob Grid-Kinder aus dem Layout → durch `div role="group"` ersetzt.
- CSS-Klassen der Briefing-Abschnitte haben das Präfix `s-` (sonst Kollision mit `.team`).

---

## 7. Hosting
- **Lokal/Raspi:** Datei ausliefern. Daten werden direkt von GitHub geholt.
- **Claude-Artifact:** dieselbe Datei. Abrufe zu anderen Hosts sind blockiert → Daten über „Manuell laden“.
- **Handy (später):** über den Raspi im Heimnetz oder das Artifact. Daten- und Kartenstand pro Gerät, Karten per Export/Import übertragen – oder D8 (Datenspiegel).

---

## 8. Tests
- `tests/make_fixture.py <ordner>` erzeugt nachgebaute Daten im geprüften Schema: 12 Völker plus 1 Antike-Volk zum Herausfiltern, Einheiten/Gebäude/Techs mit `LanguageNameId`, Hilfetexte DE/EN mit `<br>\n`, `<b>`, `•`, Namen mit Umbruch („Elite-<br>\nSteppenreiter“).
- `tests/run_test.py <app-ordner> <fixture-ordner> <screenshot-ordner>`: Playwright (Python, Chromium). Leitet die GitHub-URLs auf die Testdaten um und blockiert Fonts. **120 Prüfungen**, u. a.:
  - Datenverarbeitung: fehlende/seltene Einträge, Bereinigung, Antike-Filter
  - Tastaturfluss 3v3, Positionslabels, Prompt-Inhalt, Moduswechsel auf 2v2 (keine Position, Regel 4)
  - Map-Typ in der Map-Zeile, eingebaute Karte (African Clearing), Rückfall ohne Karte, Seekriegs-Filter nur auf Land-Maps, Start-Vorlagen je Map-Typ
  - Mausauswahl, Esc, Map-Karte samt RMS-Prompt
  - Beispielantwort: KERN, Abschnitte, Kapitel (ohne KERN), keine Spieluhr mehr
  - Tempo-Felder: Vorgabe, ungültige Eingabe, Prompt-Zeile, Reload
  - Testlauf v2 ohne ZEITPLAN: Antwortprüfung (`check_answer.py`) und vollständige Erkennung durch den Parser
  - Robustheit des Parsers, Neues Spiel, Reload/Persistenz, englische Namen
  - Fallback bei blockiertem Abruf mit manuellem Laden und Spracherkennung
  - Altersfarben (10 und 30 Tage)
  - Mobil 390 px ohne horizontales Scrollen
  - Sprachausgabe mit nachgebauter Speech-API: Weckton, Ausweichstimme, Textaufbereitung (Pfeile, Schrägstriche, Pausen), Stopp, Kapitel (Einfügen, Pause/Weiter, ←/→, Klick, KERN still, ganzes Beispiel) (nicht geprüft: echter Klang und echter Kopfhörer)
- Ausführen:
  ```powershell
  # einmalig
  py -3.13 -m venv .venv
  .venv/Scripts/python -m pip install -r tests/requirements.txt
  .venv/Scripts/python -m playwright install chromium   # nur, wenn der Browser fehlt
  # bei jeder Änderung
  .venv/Scripts/python tests/make_fixture.py tests/fix
  .venv/Scripts/python tests/run_test.py . tests/fix tests/shots
  ```
  Unter Linux/macOS: `python3 -m venv .venv` und `.venv/bin/python` statt `.venv/Scripts/python`.
- **Echte Daten:** `tests/get_real.py tests/real` lädt einen festen Stand von aoe2techtree (Commit im Skript, Update 188329), `tests/real_test.py . tests/real tests/shots` prüft damit Namen (kein Bindestrich vor Kleinbuchstaben, keine Wortteile, keine Kürzel), Ersetzt, Gebäude, Zeitalter, Bündel und Seekriegs-Markierung, baut den Prompt für das Beispielspiel aus Prompt v2 (4v4, African Clearing, ohne Seekriegs-Einträge), vergleicht ihn mit dem Golden-File `tests/golden/prompt_v2_4v4.txt` (neu schreiben: `--update-golden`) und schreibt `real_civs.json` und `prompt_real_4v4.txt` zur Sichtprüfung. Braucht einmal Netz; `tests/real/` ist nicht im Git.

---

## 9. Roadmap

### P0 – bis Samstag
1. ✓ **Echte Daten geladen** (03.12.2026): 56 Völker, Völkertexte vorhanden, Listen nach dem Fix D10 gefüllt (5 bis 33 fehlende Einträge je Volk). Noch offen: Inhaber prüft die Listen für 3–4 bekannte Völker auf Plausibilität.
2. ~~Faktor 1,7 an der Ingame-Uhr bestätigen~~ – entfällt mit der Spieluhr (Z1). era, CORS und RMS-Pfad sind geprüft.
3. **Map-Karten:** African Clearing eingebaut (M11), Map-Typen für alle Maps (M10), beides prüft Inhaber. Weitere Karten nach Samstag (B3). Bei Bedarf eigenen Text unter „Map-Karten“ → „2. Karte“ speichern.
4. **1–2 echte Spiele** spielen, die Antwort des Chats einsammeln, Prompt und Parser nachschärfen (z. B. Länge des SPRECHTEXTs, Länge der vorgelesenen Kapitel).

### P1
- **Eingebaute Map-Karten und deutsche Map-Namen** (M7, M8; zurückgestellt, bis Inhaber sie braucht): Skript für den Spielordner, Namen in die Auswahlliste, erste Karten für die 3–5 meistgespielten Maps (Vorschlag: Arena, Arabia, Black Forest, Gold Rush, Nomad), die übrigen später.
- **Konter-Einheiten** (§10).
- **Entscheidung Vue** (T1) und ggf. Umzug – sinnvoll zusammen mit P1.
- Smoke-Test mit echten Daten (§8).
- Handy-Layout: auf schmalen Bildschirmen das Briefing zuerst.

### P2
- **Datenspiegel auf dem Raspi** (D8): Cron lädt nachts `data.json` + strings nach `./data/`, die App versucht zuerst denselben Server. Damit ist die Aktualisierung automatisiert.
- Optional **direkte LLM-API** (Claude API, Key lokal/Server) statt Copy-Paste – wenn der Copy-Schritt nervt.
- Bessere Stimmen (Server-TTS) – nur, wenn die Browser-Stimmen nicht reichen.

### P3 (vielleicht)
- Python-Extraktor für die lokalen Spieldateien (D4), damit neue Völker am Patch-Tag verfügbar sind.
- „Trainer“ nach dem Spiel: 3 Quizfragen zu den Völkern, gegen die man gespielt hat; ggf. Replay-Analyse.
- Match-Erkennung (G4), falls sie sich billig und stabil lösen lässt.

---

## 10. Feature-Brainstorm: Konter-Einheiten

### 10.1 Ziel
Während des Spiels auf dem 2. Monitor: **Taste `K` → Einheit tippen** (z. B. „pala“, „elef“, „bombarde“) → in ≤ 3 Sekunden sehen:
- welche Einheiten diese Einheit gut kontern,
- **welche davon mein Volk hat** und in welcher Ausbaustufe,
- was fehlt und was die beste Alternative ist,
- optional: die Version des Gegnervolks (z. B. ohne letzte Ausbaustufe), Kurzbegründung („+Bonusschaden gegen Kavallerie“, „goldfrei“).

Rein statisch, offline, ohne LLM – passt zu G3 und läuft auch mitten im Spiel.

### 10.2 User Stories
1. *„Der Gegner baut viel Kavallerie mit schwerer Rüstung – was baue ich mit meinem Volk?“* → Liste mit ✓/◐/✗ für mein Volk.
2. *„Was kontert Elefanten allgemein?“* (ohne Volk) → generische Liste.
3. *„Mein Volk hat keine Bombarde – was nehme ich gegen Türme/Burgen?“* → Alternativen (Rammen, Tribok, Sprengsatz …), wenn verfügbar.
4. *„Wogegen ist meine Einheit gut?“* → Rückwärts-Suche, praktisch gratis mit denselben Daten.
5. **Briefing-Integration:** Der Prompt bekommt einen berechneten Abschnitt **KONTER-CHECK**: Für die Spezialeinheiten und Schlüssel-Einheitenlinien der Gegner werden meine verfügbaren Konter mitgegeben. Das LLM soll ihn im PLAN nutzen. So bleibt das LLM bei Konter-Aussagen an die Daten gebunden.

### 10.3 Mögliche Datenquellen

| Option | Was | Pro | Contra |
|---|---|---|---|
| **A – offizielle Hinweise** | Die Einheiten-Hilfetexte in `strings.json` enthalten „Strong vs. … Weak vs. …“ (Speerkämpfer 26078, Plänkler 26088, Ritter 26068, Husar 26661) | Offiziell, lokalisiert, mit jedem Patch aktuell | Freitext mit Kategorien statt Einheiten („Mounted Units“, „Ranged Soldiers“, „Spearman-line“) → Parser plus Zuordnung Kategorie → Einheitenklassen nötig. Die Hilfe-ID ist nicht in `data.json`: Annahme `HelpId = LanguageNameId + 21000`, sonst über „Create <b>Name</b>“ suchen. Deutsche Formulierung („Stark gegen …“?) ungeprüft. |
| **B – berechnet** | Aus `Attacks[{Class,Amount}]` und `Armours[{Class,Amount}]` der Einheiten in `data.json` | Objektiv, patch-sicher, findet automatisch **Spezial- und Regionaleinheiten** jedes Volks | Basiswerte ohne Schmiede-Upgrades und Völkerboni. Reichweite, Tempo, Flächenschaden, Bekehrung und Kostenkontext fehlen → als Begründung und Kandidatensuche, nicht als alleiniges Ranking. |
| **C – kuratiert** | `counters.json` mit ca. 30 Einheitenlinien: harte/weiche Konter + Notiz | Deckt ab, was die Formel nicht sieht (Mönche gegen Elefanten, Onager gegen Massen von Bogenschützen, Husaren gegen Belagerung/Mönche) | Pflegeaufwand. Erstentwurf per LLM möglich, dann gegen A/B prüfen. |
| **D – LLM** | Prompt „Erkläre Konter X für mein Volk“ (Copy-Paste wie das Briefing) | Nuancen, Spielweise | Langsam, nicht für die Schnellansicht |
| **E – extern** | AoE Scout (Schlachtsimulator), aoe2.ai (Konter-Übersichten) | Fertig | Keine API → nur verlinken („Im Simulator prüfen“) |

**Empfehlung:** A + B als automatische Basis, C als dünne Korrekturschicht (nur Ergänzungen/Overrides), D optional, E als Link.
- Begründung: A und B bleiben mit dem Daten-Update aus D1 automatisch aktuell. C wird nur dort nötig, wo die Mechanik nicht in Zahlen steckt.

### 10.4 Algorithmus-Skizze
1. **Einheitenlinien** (Basis → Ausbaustufen, z. B. Speerkämpfer → Pikenier → Hellebardier):
   - `data.json` enthält `unit_upgrades` (120 Einträge; laut Stichprobe je verbesserter Einheit die Upgrade-Tech, nicht die Vorstufe). Prüfen, ob sich Linien daraus ableiten lassen, sonst kleine kuratierte `lines.json` (IDs bzw. `internal_name` je Stufe).
   - Die IDs mit den echten Daten **prüfen** (bestätigt: Bogenschütze 4 = „ARCHR“, Husar 441).
   - Spezialeinheiten = Linie aus Basis + Elite.
2. **Beste verfügbare Stufe pro Volk** = höchste Stufe der Linie, die in `civs[civ].Unit` vorkommt. Status: ✓ (letzte Stufe), ◐ (niedrigere Stufe), ✗ (Linie fehlt).
3. **Schaden** von A auf B (AoE2-Formel):
   `dmg = max(1, Σ_k max(0, atk_A,k − arm_B,k))` über alle Klassen *k*, die **B in seinen Armours hat** (Nahkampf und Durchbohrung sind ebenfalls Klassen).
   - Daraus: Treffer bis zum Tod = `ceil(HP_B / dmg)`, Zeit = Treffer × `ReloadTime_A`.
4. **Rohwert eines Duells** (als Sortierhilfe, ausdrücklich „Basiswerte“):
   `score = (TTK_B→A / TTK_A→B) × (Kosten_B / Kosten_A)`.
   - Kosten = Summe der Ressourcen; Gold evtl. mit 1,5 gewichtet – **Annahme, zu diskutieren**.
   - Reichweite/Tempo in v1 nicht berücksichtigen, stattdessen Hinweise aus A/C.
5. **Kandidaten:** alle Einheiten, die mein Volk bauen kann (ohne Dorfbewohner/Handel; Schiffe nur auf Wasser-Maps; für Gebäude-Ziele die Belagerung).
   - Reihenfolge: offizieller Hinweis (A) > kuratiert (C) > Rohwert (B). Maximal 5 anzeigen.
6. **Begründung** je Kandidat aus B: greifende Bonusklassen, z. B. „+Bonus gegen Kavallerie“. Werte nur anzeigen, wenn sie aus den Daten stammen.
7. **Gegnervolk (optional):** nimmt dessen beste Stufe der Ziel-Einheit und zeigt dessen „Fehlt im Tech Tree“ (aus D5), soweit relevant.
8. **Fehlt ein Konter (✗):** nächstbester Kandidat derselben Rolle (Rollen aus C, z. B. „anti-Gebäude“, „anti-Kavallerie“).

**Rüstungs-/Angriffsklassen** (Bezeichnungen größtenteils **Annahme** aus Community-Wissen, mit den Daten abgleichen):
- 1 Infanterie · 3 Durchbohrung · 4 Nahkampf · 5 Kriegselefanten · 8 Kavallerie · 11 Gebäude · 15 Bogenschützen · 16 Schiffe · 17 Rammen · 19 Spezialeinheiten · 20 Belagerung · 21 Standardgebäude · 23 Schießpulver · 25 Mönche · 27 Speerkämpfer · 28 Berittene Bogenschützen · 29 Adlerkrieger · 30 Kamele
- Belegt aus den Daten: Der Husar hat Angriff gegen Klasse 25 – passt zu „stark gegen Klostereinheiten“ –, und eine Ritter-Variante (UTKNI) hat Bonus gegen 29 und 21.

### 10.5 Oberfläche (Skizze)
```
Konter   [ pala________ ]   Gegner: [Franken ▾]   Ich: Briten (aus der Aufstellung)
Ziel: Paladin – Gegner hat die volle Linie
Offiziell: stark gegen Infanterie, Fußbogenschützen · schwach gegen Speer-Linie, Kamele, Mönche
 ✓ Hellebardier     Bonus gegen Kavallerie · goldfrei            [Simulator]
 ◐ Kamelreiter      nur Schwerer Kamelreiter · Bonus gegen Kav.
 ✓ Mönch            Bekehrung (kuratiert)
 ✗ <Spezialeinheit> fehlt → Alternative: …
(Beispielzeilen, keine geprüften Völkerfakten)
```
- Platz: eigener Bereich im Briefing (unter dem KERN) oder Dialog. Taste `K` fokussiert das Feld, Enter wählt, Esc schließt.
- Kleine **Aliasliste** (DE/EN/Spielerjargon): „pala“, „kamel/camel“, „bbc/bombarde“, „ca/berittene“, „skirm/plänkler“, „halb/helle“, „elef/ele“, „ram“, „treb/tribok“, „mango/onager“ …
- Zielauswahl auch für **Gebäude** (Turm, Burg) und **Schiffe**.

### 10.6 Integration ins Briefing (KONTER-CHECK im Prompt)
- Für jedes Gegnervolk: Spezialeinheit(en) + „seltene“ Einheiten (D5) + Linien, bei denen es die letzte Stufe hat → je die Top-3-Konter aus §10.4 **für mein Volk** (bei Teams optional auch für Verbündete).
- Als knappe Liste in den Prompt. Neue Regel: „Konter-Empfehlungen nur aus dem KONTER-CHECK oder klar als allgemein kennzeichnen.“

### 10.7 Reihenfolge und grober Aufwand
1. Datenlage mit echten Daten prüfen: Regel für die Hilfe-ID, deutsche „Stark/Schwach“-Formulierung, Klassen-IDs, Linien-IDs – 1–2 h
2. `lines.json` + Verfügbarkeit pro Volk – 2–3 h
3. Option A: Parser + Zuordnung der Kategorien – 2–3 h
4. Option B: Schaden/Bonus/Rohwert – 2 h
5. Oberfläche + Tastatur + Aliase – 2–3 h
6. KONTER-CHECK im Prompt – 1 h
7. Tests (Fixture um Attacks/Armours und Hilfetexte erweitern) – 2 h

### 10.8 Risiken
- Basiswerte ohne Upgrades können im späten Spiel täuschen → überall „Basiswerte“ kennzeichnen. Schmiede-Upgrades evtl. später als einfache Tabelle (+1/+2 …).
- Völkerboni stehen nur als Text → werden nicht verrechnet (das LLM kann sie im Briefing berücksichtigen).
- Mönch, Flächenschaden, Reichweite: Die Formel sieht das nicht → C.
- Neue Völker, die in der Quelle fehlen (D3): Konter für sie können nicht berechnet werden → kennzeichnen.

---

## 11. Arbeitsregeln für die Weiterentwicklung
- Oberfläche und Prompt derzeit auf Deutsch, Englisch kommt dazu (U10).
- Reine Funktionen (Datenverarbeitung, Prompt, Parser, Konter-Berechnung) ohne DOM-Zugriff halten – das ist testbar und erleichtert einen Vue-Umzug.
- Prompt und Parser nur gemeinsam ändern (§5.4).
- **Keine Live-Spieldaten** lesen (G3).
- Nach jeder Änderung die Tests laufen lassen (§8). Neue Features bekommen Fixture-Daten und Prüfungen.
- Neue Annahmen und Entscheidungen hier in §3 nachtragen (mit „Von“ und Begründung).
