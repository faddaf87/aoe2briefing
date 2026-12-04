# AIofEmpires – Plan und Übergabe

Stand: 04.12.2026 · Prototyp 0.1 · Ziel: am Samstag, 05.12.2026, im echten Spiel nutzbar

Dieses Dokument ist die Grundlage für die Weiterarbeit (z. B. mit Claude Code). Es beschreibt Ziel, Ist-Stand, alle bisherigen Annahmen und Ideen – von Inhaber und von Claude –, welche davon umgesetzt wurden und warum, sowie die nächsten Schritte. §10 ist ein Brainstorm für das nächste Feature „Konter-Einheiten“.

---

## 1. Kurzfassung

- **Was:** Eine Web-App (eine HTML-Datei, kein Build), die vor bzw. in den ersten Minuten eines Spiels von *Age of Empires II: Definitive Edition* ein Briefing liefert, in Kapiteln: Map samt Start, mein Volk, Verbündete, unsere Kombi, Gegner, Gegner-Kombi, Gegner-Erwartung; dazu drei Kernzeilen mit dem Plan in einem Satz (U16, U17).
- **Wie:** Aufstellung per Tastatur eingeben → App baut einen Prompt mit **geprüften Fakten aus den Spieldaten** → Prompt in einen LLM-Chat kopieren → Antwort zurück in die App → Anzeige (2. Monitor) und **Vorlesen** aller Abschnitte außer KERN, Kapitel für Kapitel, jedes per Klick wiederholbar (Z1, U16).
- **Prinzip:** Das LLM schreibt den Text zusammen und leitet daraus den Plan ab. Die Fakten zu den Völkern liefert die App aus den Spieldaten und nicht das Gedächtnis des Modells.
- **Status:** Prototyp läuft, 124 automatische Browser-Tests und 32 Prüfungen mit echten Daten grün. Daten-Abruf am 03.12.2026 erstmals mit **echten Daten** geprüft (56 Völker, siehe §4.3 und D10). Offen: ein echtes Spiel mit echter Chat-Antwort, der Weg dorthin steht in der Roadmap bis Samstag (§9, P0).

---

## 2. Ziel und Rahmenbedingungen (von Inhaber)

### 2.1 Gewünschter Inhalt (in den ersten max. 5 Minuten verdaulich)
- a) Übersicht über die Map (z. B. „Stein nur am Rand“, „viel Gold in der Mitte, aber viele wilde Tiere“)
- b) Was die gegnerischen Völker gut können und wogegen sie schlecht sind
- c) Dasselbe für das eigene Volk und die Verbündeten
- d) Gute Synergien der Völkerkombinationen – für Verbündete und Gegner
- e) Schwachstellen der Kombinationen – für Verbündete und Gegner
- f) Daraus abgeleitete Strategien, vor allem fürs eigene Team, plus ein kurzes „Worauf man sich beim Gegner einstellen sollte“ *(Seit U16 ohne eigenen PLAN-Abschnitt: Der Plan steht als Zeile im KERN, die Rolle in MEIN VOLK, der Auslöser für einen Wechsel in GEGNER-ERWARTUNG. Weil der KERN nicht vorgelesen wird, hört man den Plan nicht; das bleibt so, bis ihn jemand vermisst (N1).)*

### 2.2 Rahmen
- Inhaber ist **Gelegenheitsspieler** → **kein Overengineering**.
- **Kein Ingame-Overlay** nötig.
- **Keinerlei Live-Informationen**, alles statisch (Map und Völker sind beim Spielstart allen bekannt). „Quasi-Coaching“ zu späteren Spielzeiten ist erwünscht – aber zeitbasiert, nicht auf Basis des Spielzustands. *(Seit Z1 ohne Ansagen zur Spielzeit, mit Z3 ganz ohne Minutenangaben: Das Briefing ist statisch, GEGNER-ERWARTUNG gliedert nach Zeitaltern (U18), konkrete Anweisungen gibt es nur für den Start (S4). Für Neues im Spiel gibt es „Update: …“ (Regel 11).)*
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
| G9 | Zeitbasierte Hinweise („Quasi-Coaching“) | Inhaber (Wunsch), Claude (Umsetzung) | **entfallen** (Inhaber, 04.12.2026, Z1), endgültig | Bis Z1 verlangte der Prompt einen ZEITPLAN mit `MM:SS | Hinweis` (Spielzeit), und die App sagte die Hinweise zur Spieluhr an. Heute: kein ZEITPLAN im Prompt, keine Spieluhr. Die Inhalte stehen im PLAN nach Zeitaltern mit Wirtschafts-Checks (U14). Mit Z3 entfallen auch „Mein Tempo“ (U13), das Einsortieren alter ZEITPLÄNE (Z2) und alle Minutenangaben. |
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
| D14 | Datenformat v2: Einträge mit Seekriegs-Markierung, „Ersetzt“ und „Gebäude“ (Hilfetexte ohne Kosten, Weiterentwicklungen, Platzhalter); Daten im alten Format gelten als „keine Daten“ | Claude | übernommen, abgelöst durch v3 (D17) | Nach dem Update einmal „Jetzt aktualisieren“. Altersanzeige und Warnfarben bleiben unverändert. Die Erklärung der Weide ist in den Spieldaten fast der Feld-Text. |
| D15 | Inka-Nahrungsrabatt 15/20/25/30 % ist aktuell | Inhaber (A8), Claude (geprüft 04.12.2026) | bestätigt | [Update 177723](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-177723/) hat von 5/10/15/20 % erhöht, die lokalen Spieltexte stimmen überein. aoe2insights ist veraltet. Kein Abgleich-Mechanismus nötig. |
| D16 | In Bonustexten ein Name pro Sache (`HELP_ALIAS`: „Wehrkirche“ → „Befestigte Kirche“, nur Armenier) und fehlendes Leerzeichen nach Komma ergänzen (Tataren: „Linie,Steppenlanzenreiter“) | Claude (beim Abgleich mit Prompt v2) | umgesetzt 04.12.2026 | Fällt in A2. „Infanterieeinheit“ (Armenier, Kitan) steht so in den Spieldaten und bleibt; Prompt v2 hatte das von Hand geglättet. Wirkt erst nach „Jetzt aktualisieren“. Die externe Prüfung bringt „Infanterieeinheit“ erneut auf (R7), die Entscheidung bleibt. |
| D17 | Datenformat v3: deutsche Völker- und Gebäudetexte vorlesbar (R3), Gebäudetexte mit Schlusspunkt (R6), „Ersetzt“-Einträge ohne Ersatz mit `none` (Hunnen: „Haus nicht nötig“). Daten älterer Formate gelten als „keine Daten“ | Claude | umgesetzt 04.12.2026 | Die Änderungen wirken nur nach „Jetzt aktualisieren“. Mit dem neuen Format zeigt die App bis dahin „Keine Völkerdaten“, man kann den Schritt also nicht vergessen. Altersanzeige und Warnfarben bleiben. |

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
| M11 | Eingebaute Map-Karten (`MAP_CARDS`): Abschnitte „Fakten“ und „Bewährt“, Kopf „# MAP-KARTE: Name (geprüft)“, Quellen und Prüfdatum nur im Code, nicht im Prompt. Erste Karte: African Clearing | Auftrag Prompt v2 (B1/B2) | umgesetzt 04.12.2026, **Inhaber prüft die Karte** | Gegenüber dem Entwurf in Prompt v2 korrigiert nach Skript und Quellen: „offene Fläche“ statt „Savanne“; Jagd: Zebras, zum Locken je nach Spiel Elefanten, Nashörner, Warzen- oder Buschschweine (keine Strauße im Skript); Herdentiere Schafe oder Ziegen; keine Raubtiere; Teichgröße „4 × 4“ weggelassen (nicht belegt); „Guter Platz“ statt „Bester Platz“ (Quellen uneins). Die Zahlen +275 Holz/+100 Stein stammen aus dem Auftrag (Fandom, Abruf gesperrt); das Skript setzt `nomad_resources`. Eigene Karten aus dem Dialog haben Vorrang (Kopf „(eigene Notizen)“). Strauße am 04.12.2026 erneut geprüft (R4): Die Karte nutzt das Klima `PH_AFRICAN` mit Zebra als einziger Jagd, Strauße gibt es in `F_seasons.inc` nur im Wüsten-Klima. Begriffe seit R5 wie in den Spieltexten: „Küstenfische“, „Beerensträucher“, „Nutztiere“, „Wehrhafte Tiere zum Locken wie Wildschweine“. |
| M12 | Ohne Karte steht im Prompt nur „Keine geprüfte Map-Karte vorhanden.“, Regel 3: Map-Fakten nur aus der MAP-KARTE, sonst nur den Map-Typ nennen | Prompt v2 | umgesetzt 04.12.2026 | Ersetzt M5: Das Modell soll keine Map-Details raten. |
| M13 | Auf Land-Maps Seekriegs-Einträge (`sea`) aus „Fehlt“, „Seltener“ und „Gebäude“ weglassen, mit Hinweissatz unter VÖLKER-FAKTEN (A4) | Auftrag Prompt v2 | umgesetzt 04.12.2026 | Nur bei Typ Land; bei Hybrid, Wasser und unbekanntem Typ bleibt alles drin. Die offiziellen Bonustexte bleiben unverändert, auch wenn sie Schiffe nennen (z. B. Armenier: Dromone). |
| S1 | Start-Vorlagen (`START_TEMPLATES`) als eigener Prompt-Abschnitt „# START-VORLAGE: … (geprüft)“ mit nummerierten Schritten; Regel 4 verlangt dieselben Schritte in derselben Reihenfolge, Ortsangaben (Teich, Tiere) aus der MAP-KARTE sind erlaubt | Auftrag Prompt v2 (C1/C2), Claude | umgesetzt 04.12.2026; seit U16 unter **Start:** im Abschnitt MAP statt im SPRECHTEXT | Der Satz zu den Ortsangaben ist neu gegenüber Prompt v2: Die Nomad-Vorlage ist allgemein gehalten (S2), die Besonderheiten von African Clearing stehen in der Karte. Ohne Vorlage: kein Abschnitt, Regel 4 verlangt wenige allgemein gültige Schritte, SPRECHTEXT wie bisher („alle konkreten Schritte der ersten fünf Spielminuten“). Regeln werden jetzt fortlaufend nummeriert. |
| S2 | Vorlage „Nomad“ allgemein für alle Nomad-Starts, nicht nur African Clearing | Claude | umgesetzt 04.12.2026, mit S4 auf vier Schritte gekürzt, **Inhaber prüft** | Abweichung vom Entwurf in Prompt v2: „Die Dorfbewohner finden“ statt „Alle drei“, „nahe an Nahrung und Holz“ statt „an einem Teich nahe dem Randwald“, „nächste Nahrung“ statt „Uferfische“, „Herdentiere/wehrhafte Tiere“ statt „Ziegen/Elefanten“. Gilt für African Clearing, Land Nomad, Steppe und Nomad. Mit R5 nutzen Vorlage und Karte die Wörter der Spieltexte („Nutztiere“ statt „Herdentiere“). |
| S3 | Vorlage „Standard Land“ (18 Dorfbewohner, Webstuhl, Feudalzeit mit 500 Nahrung), vereinfacht nach ageofempires.substack.com/p/aoe2-scout-rush-guide | Claude | **entfernt** mit S4 (Inhaber, 04.12.2026) | Galt für alle Land-Maps ohne besonderen Start. Liquipedia und Windows Central waren nicht abrufbar. Die Schritte stehen in der Git-Historie (Commit 78c0a9f), falls eine Build-Order später zurückkommt. |
| S4 | Im Abschnitt MAP unter **Start:** nur Schritte, die von der Map abhängen, dazu als letzter Stichpunkt die Erinnerung „Dorfzentrum ohne Pause, Häuser rechtzeitig“. Die Nomad-Vorlage behält die Schritte 1 bis 3 (Dorfbewohner finden, Dorfzentrum bauen, dritter Dorfbewohner) und „Nutztiere holen, wehrhafte Tiere nur mit mehreren“. Die Vorlage „Standard Land“ entfällt (S3). Ohne Vorlage steht unter **Start:** nur die Erinnerung, was aus der MAP-KARTE folgt (z. B. „Dorfzentrum an den Randwald“), steht davor | Inhaber (eigenes Intro: Map, Folgerungen, eigenes Volk, Synergien mit der Map, Erinnerung ans Dorfzentrum), Claude (Empfehlung) | umgesetzt 04.12.2026 | Eine vorgelesene Build-Order läuft nicht im Takt mit dem Spiel: Wenn das Kapitel kommt, ist man noch weit weg von „Dorfbewohner 7 lockt den Eber“, und neun Schritte nach einmal Hören merkt sich niemand. Die Erinnerung passt das Modell an Boni an (Hunnen brauchen keine Häuser). Auswahl jetzt: Karte (`start`) → Map-Eintrag (`start`) → Nomad-Start; Graupel und Pilgrims behalten `start: ''` (Nomad-Start per Transportschiff). Erledigt Z4. |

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
| U11 | Antworten knapp: Stichpunkte, kein „laut <Quelle>“, keine Absicherungen wie „wahrscheinlich“ (auch nicht in GEGNER-ERWARTUNG) | Inhaber | übernommen (Regel 10 im Prompt) | Dass es KI-Vorschläge sind, ist bekannt und lenkt nur ab. Claude: SPRECHTEXT bleibt in kurzen Sätzen, weil er vorgelesen wird (SPRECHTEXT entfallen mit U16, seitdem gilt die Stichpunkt-Regel für alle Abschnitte außer KERN); KERN behält sein Format für den Parser (ZEITPLAN entfallen, Z1). Einzige erlaubte Markierung ist „(ungeprüft)“ bei Völkern oder Maps ohne geprüfte Daten. Wirkung mit echten Chat-Antworten noch prüfen. |
| U12 | Keine Dopplung zwischen SPRECHTEXT und frühen Zeitplan-Hinweisen: Die Schritte bis etwa Minute 5 stehen nur im SPRECHTEXT, der ZEITPLAN beginnt frühestens bei 05:00 | Inhaber | ZEITPLAN-Teil **entfallen** (Z1), Rest **entfallen** mit U16 (kein SPRECHTEXT, keine Zusammenfassung mehr) | Anlass: African Clearing, der Hinweis bei 01:00 wiederholte den SPRECHTEXT. Claude: Start-Schritte in Reihenfolge und ohne Uhrzeiten, weil das Intro nicht auf der Spieluhr läuft (T13); Zeitplan dafür 5 bis 8 statt 6 bis 10 Zeilen; Inhaber: SPRECHTEXT darf bis zu zwei Minuten dauern (Prompt: 60 bis 120 Sekunden, vorher 90). Zwei Minuten sind bei Faktor 1,7 rund 3:24 Spielzeit, also vor dem ersten Hinweis fertig, wenn das Intro spätestens mit dem Spiel startet. Inhaber: Zwischen Intro und erstem Hinweis steht „Die ersten fünf Minuten deckt das Intro ab.“ (nur Anzeige, sichtbar, sobald SPRECHTEXT und Zeitplan da sind). Inhaber: Der SPRECHTEXT endet mit einer Zusammenfassung der Start-Schritte nach einem klar hörbaren Trennsatz. Claude: fester Satz „Zusammenfassung für die ersten fünf Minuten.“ in eigener Zeile (keine Überschrift, sonst trennt der Parser dort ab), danach höchstens fünf sehr kurze Sätze; die 120 Sekunden gelten einschließlich Zusammenfassung. Der Parser nimmt weiterhin jede Zeit an, frühere Hinweise werden also nicht gefiltert. Wirkung mit echter Chat-Antwort noch prüfen. Mit Z3 wird der Trennsatz zu „Zusammenfassung für den Start.“; ob danach mehr als die Start-Schritte kommt, klärt Z4. |
| Z1 | Zeitplan und Spieluhr entfallen. Vorgelesen werden alle Abschnitte außer KERN als Kapitel (SPRECHTEXT zuerst, dann wie angezeigt), jedes mit gesprochener Überschrift; Kapitel laufen nach dem Einfügen automatisch durch. V = Pause/Weiter, ←/→ = voriges/nächstes Kapitel, Klick auf ein Kapitel springt dorthin | Inhaber (04.12.2026: Minuten-Hinweise sind nach ein paar Minuten meist überholt; Audio für alle Abschnitte), Claude (Umsetzung) | umgesetzt 04.12.2026; seit U16 ohne SPRECHTEXT, die Kapitel beginnen mit Map | Claude: KERN wird nicht vorgelesen (steht groß auf dem Schirm und fasst nur zusammen). Die Wirtschafts-Checks aus dem ZEITPLAN stehen jetzt im PLAN (mindestens zwei Stichpunkte). Neue Prompt-Regel: alles außer KERN wird vorgelesen, also keine Pfeile, Schrägstriche oder Abkürzungen; die Aufbereitung liest trotzdem „10/15/20“ als „10, 15, 20“ und andere Schrägstriche als „oder“ (bei den Schreibweisen der Völkertexte falsch, R3). Entfallen: Spieluhr, Faktor-Einstellung, „Uhr stellen“, ±10 s, „Minute X“, Schalter „Zeitplan-Hinweise ansagen“, Hinweis „Die ersten fünf Minuten deckt das Intro ab“, Leertaste. Gespeicherte Einstellungen `speed` und `coachVoice` werden beim Laden verworfen. Ein ZEITPLAN in alten Antworten wird in den PLAN einsortiert (Z2, entfällt mit Z3). Weckton und Ausweichstimme bleiben (T9). ← am Anfang eines Kapitels springt zum vorigen, nicht an den Kapitelanfang; jeder Sprung liest sofort weiter. |
| Z2 | Ein ZEITPLAN in einer eingefügten Antwort bekommt kein eigenes Kapitel mehr. Einträge, die der PLAN schon enthält, entfallen. Die übrigen kommen als „Minute X: …“ in den PLAN-Block des Zeitalters, in dem ich laut „Mein Tempo“ gerade bin | Inhaber (04.12.2026: ZEITPLAN in der Oberfläche noch sichtbar; entfernen, wichtige Infos in die passenden Kapitel), Claude (Umsetzung) | **entfernt** mit Z3 (Inhaber, 04.12.2026: keine Rückwärtskompatibilität nötig), Code und Tests zurückgebaut am 04.12.2026 | Quellen eines ZEITPLANs: die gespeicherte letzte Antwort, `docs/prompt-v2/AoE2 Testlauf v2.md` oder ein Chat, der noch einen älteren Prompt im Verlauf hat. Claude: Zeitalter aus der Spielminute: vor der Feudalzeit-Minute Dunkle Zeit, vor der Ritterzeit-Minute Feudalzeit, danach Ritterzeit. Für die Imperialzeit gibt es kein Tempo-Feld, also auch keine Schätzung. Fehlt der Block, wird er an der richtigen Stelle angelegt (vor **Wechsel …**); fehlt der PLAN, wird er angelegt. „Schon enthalten“ heißt: mindestens 60 % der Wortstämme des Eintrags (erste 5 Buchstaben, Wörter ab 4 Buchstaben, ohne Füllwörter) stehen in einem PLAN-Block desselben oder eines benachbarten Zeitalters oder in einem Block ohne Zeitalter. Beim Testlauf v2 bleiben 2 von 8 Einträgen: „Minute 6: Prüf, ob das Dorfzentrum durchgehend ausbildet und ein Haus im Bau ist.“ und „Minute 19: Bau eine Schmiede und erforsche dann die Ritterzeit.“ Grenze: Ein Hinweis mit wenigen Stichwörtern kann fälschlich als enthalten gelten. Prompt unverändert, nur der Parser ändert sich (§5.4). |
| Z3 | Keine Minutenangaben, weder im Prompt noch in der Antwort. Zeitpunkte nur über Zeitalter oder Ereignisse („sobald das zweite Haus steht“). Das Briefing bleibt statisch, konkrete Anweisungen gibt es nur für den Start (START-VORLAGE, Zusammenfassung am Ende des SPRECHTEXTs) | Inhaber (04.12.2026: Minuten sind sehr spekulativ und lenken ab, ohne vorgeschlagene Build-Order ergeben sie keinen Sinn; keine Rückwärtskompatibilität nötig), Anlass R2 | **umgesetzt** 04.12.2026 (zusammen mit U16: Trennsatz und SPRECHTEXT-Regeln entfallen ganz) | Entfallen: Tempo-Zeile und Regel 8 im Prompt, Tempo-Felder in den Einstellungen (U13, gespeicherte Werte werden ignoriert), das Einsortieren alter ZEITPLÄNE samt Tests (Z2; ein ZEITPLAN gilt danach als unbekannter Abschnitt, T5), Claudes Vorschlag „Dorfbewohner-Ziel je Zeitalter“ (auch das sind Zahlen ohne Build-Order). Zu ändern: Regel 5 ohne „typische Timings“, sonst bringt das Modell Minuten aus dem Gedächtnis mit; Beispiel in Regel 10 ohne Minute (etwa „Späher-Angriff in der Feudalzeit“); neue Regel „keine Minuten- oder Uhrzeitangaben“; Trennsatz „Zusammenfassung für den Start.“ statt „… für die ersten fünf Minuten.“ (Vorschlag Claude; Prompt, `check_answer.py`, Beispielantwort, `tests/golden/testlauf_v2.md`), ebenso der SPRECHTEXT ohne Vorlage („Schritte der ersten fünf Spielminuten“); `check_answer.py` sucht in allen Abschnitten nach Minutenangaben („Minute“, „12:30“); Beispielantwort („Späher ab etwa Minute neun“) und „Stimme testen“ („Feudalzeit in zwei Minuten“) ohne Minuten. Bleibt: PLAN nach Zeitaltern (Spielzustand, keine Uhrzeit), „Wechsel: Wenn …, dann …“, die Zahlen der Vorlage Standard Land (Reihenfolge, keine Zeiten), „die ersten Minuten“ im Kopf des Prompts (keine Zeit zum Handeln). Ein Tempo lässt sich bei Bedarf im Feld „Über mich“ angeben (G11). |
| Z4 | Erinnerungen am Ende des SPRECHTEXTs: Die Zusammenfassung wiederholt bisher nur die Start-Schritte („nichts Neues“). Sollen dort auch dauerhafte Erinnerungen stehen, etwa „Dorfzentrum nie leer, Häuser vor dem Limit“? | Claude (Frage zu Z3) | **entschieden** mit U16 und S4 (Inhaber, 04.12.2026): ja, als letzter Stichpunkt unter **Start:** im Abschnitt MAP; den SPRECHTEXT gibt es nicht mehr | Vor der Umsetzung von Z3 klären: Beides ändert die Formatbeschreibung des SPRECHTEXTs, so wird das Golden-File nur einmal neu geschrieben. Wenn ja: ein Satz mehr in der Formatbeschreibung, der Trennsatz bleibt. |
| U13 | Mein Tempo: zwei Felder in den Einstellungen (Feudalzeit, Ritterzeit in Spielminuten, Vorgabe 12 und 22), dauerhaft gespeichert, im Prompt als Zeile „Mein Tempo (Spieluhr): Feudalzeit meist bei etwa 12 Minuten, Ritterzeit bei etwa 22 Minuten.“ | Auftrag Prompt v2 (E) | **entfernt** mit Z3 (Inhaber, 04.12.2026), zurückgebaut am 04.12.2026; gespeicherte Werte werden ignoriert und beim nächsten Speichern verworfen | Damit passen die Zeitangaben zu einem Gelegenheitsspieler statt zu Profi-Timings (Regel dazu kommt mit Paket D). Ganze Minuten von 5 bis 90; ungültige Eingaben werden verworfen. „Spieluhr“ meint die Uhr im Spiel. |
| U14 | Prompt nach Prompt v2 (Auftrag D): Kopf ohne „nach Wichtigkeit sortiert“, Tempo-Zeile, Regeln 1–11 wie v2, dazu Regel 12 (alles außer KERN wird vorgelesen); SPRECHTEXT 150 bis 250 Wörter; PLAN mit Zwischentiteln je Zeitalter, Wirtschafts-Checks und **Wechsel und Team:** | Auftrag Prompt v2 (D) | umgesetzt 04.12.2026, Ausgabeformat mit U16 bis U18 umgebaut, Tempo-Zeile entfernt (Z3), **Inhaber sieht den Golden-Prompt durch** | Abweichungen von v2: kein ZEITPLAN (Z1, die Wirtschafts-Checks stehen im PLAN), Regel 4 erlaubt Ortsangaben aus der MAP-KARTE (S1), Karte und Nomad-Vorlage korrigiert (M11, S2), Zeitalter direkt an der Technologie (D12), Gebäudetexte aus den Daten (A5). Varianten: 2v2 ohne Position, mit Teamboni-Satz und **Wechsel und Team:**; 1v1 ohne Teamboni-Satz, „Für das Gegnervolk“, Zwischentitel **Wechsel:**. Golden-File `tests/golden/prompt_v2_4v4.txt` aus echten Daten (festes aoe2techtree-Commit), Ladedatum neutralisiert; nach Änderungen mit `--update-golden` neu schreiben. Ändert sich mit Z3 (Tempo-Zeile, Regeln 5, 8 und 10, Trennsatz), R3 (Schreibweise der Völkertexte) und R5 (Begriffe der Karte); danach neu durchsehen. |
| U15 | Antwortprüfung nur in den Tests (`tests/check_answer.py`, abgeleitet aus `docs/prompt-v2/check_output.py`), nicht in der App | Auftrag Prompt v2 (H), Claude | umgesetzt 04.12.2026, mit U16 umgebaut | Prüft seit U16: Überschriften (Teamspiel oder 1v1), KERN, keine Absicherungen, keine Minuten- oder Uhrzeitangaben in allen Abschnitten (Z3), Stichpunkte höchstens 12 Wörter, höchstens drei Stichpunkte je Volk, MEIN VOLK 3 bis 5 Stichpunkte, MAP mit höchstens 4 Stichpunkten vor **Start:** und der Erinnerung ans Dorfzentrum zuletzt, GEGNER-ERWARTUNG mit „Wenn …, dann …“ zuletzt, in allen vorgelesenen Abschnitten keine Pfeile, Schrägstriche und Abkürzungen (R3). `tests/golden/antwort_4v4.md` (vorher `testlauf_v2.md`) ist der Testlauf aus Prompt v2, von Hand in die Kapitel übertragen; er besteht alle Prüfungen, und die App erkennt ihn vollständig. Für echte Chat-Antworten (§9 P0) von Hand: `.venv/Scripts/python tests/check_answer.py <datei>`. |
| U16 | Kein SPRECHTEXT und kein PLAN mehr. Die Antwort besteht aus KERN (nur Anzeige) und Kapiteln, die nach dem Einfügen nacheinander vorgelesen werden; jedes lässt sich anklicken und wiederholen (Z1) | Inhaber (04.12.2026: Intro so, wie er es selbst sprechen würde: Map, Folgerungen, eigenes Volk, Synergien mit der Map, Erinnerung ans Dorfzentrum; dann „eigentlich braucht es keinen Sprechtext“; PLAN vorerst weg, GEGNER-ERWARTUNG bleibt), Claude (Prüfung) | umgesetzt 04.12.2026 | Der SPRECHTEXT (227 Wörter im Testlauf v2) hatte nur einen eigenen Inhalt, den Start; Map-Satz, Plan, größte Gefahr und „für später“ standen auch in MAP, KERN, PLAN und GEGNER-ERWARTUNG, die Zusammenfassung wiederholte den Start. Wiederholen geht jetzt mit Klick oder ←. Der Start zieht in den Abschnitt MAP (S4). Prompt v3: Vorlesen der Beispielantwort 4v4 ohne KERN 401 statt 653 Wörter, bei Sprechtempo 1,05 rund 2,5 bis 3 statt 4 bis 4,5 Minuten. Erledigt R1 weitgehend und Z4. Ein SPRECHTEXT, PLAN oder ZEITPLAN aus älteren Antworten gilt als unbekannter Abschnitt (T5). |
| U17 | Kapitel und Reihenfolge: Map → Mein Volk → Verbündete → Unsere Kombi → Gegner → Gegner-Kombi → Gegner-Erwartung. Im 1v1: Map → Mein Volk → Gegner → Matchup → Gegner-Erwartung. Überschriften im Prompt: `## MEIN VOLK`, `## VERBÜNDETE`, `## UNSERE KOMBI`, `## GEGNER-KOMBI`, `## MATCHUP` | Inhaber (Vorschlag „Map, My Civ, My Team, Enemy, Our boni/mali, Enemy boni/mali, Gegner-Erwartung“), Claude (Namen und Reihenfolge), Inhaber (bestätigt 04.12.2026) | umgesetzt 04.12.2026 | „Verbündete“ statt „Mein Team“, weil das eigene Volk ein eigenes Kapitel hat. „Kombi“ statt „Boni/Mali“: „Boni“ heißen im Spiel die Völkerboni, die schon im Prompt stehen, das Modell würde sie sonst wiederholen statt das Zusammenspiel zu beschreiben. Nach Seiten gruppiert, damit jede Kombi direkt nach den Völkern kommt, um die es geht; das ist beim Zuhören leichter. GEGNER-ERWARTUNG zuletzt als „was kommt“. Gesprochene Überschrift = angezeigter Titel. Farben: unsere Seite blau, Gegner rot. |
| U18 | Inhalte ohne Überschneidung: MAP = höchstens 4 Stichpunkte Fakten und Folgerungen (z. B. wo das Dorfzentrum hinkommt), dann **Start:** (S4). MEIN VOLK = 3 bis 5 Stichpunkte: Stärken, Schwächen, was mein Volk auf dieser Map nutzt, Rolle im Team (1v1: womit ich spiele). GEGNER = je Volk Stärken, Schwächen, Konter. Kombis = nur das Zusammenspiel inklusive Teamboni, keine Boni einzelner Völker. GEGNER-ERWARTUNG = 3 bis 5 Stichpunkte, was in welchem Zeitalter kommt und woran ich es erkenne, zuletzt „Wenn …, dann …“ (übernimmt den Wechsel aus dem PLAN). KERN bleibt mit Map, Plan, Achtung | Claude (Vorschlag), Inhaber (bestätigt 04.12.2026) | umgesetzt 04.12.2026 | Im Testlauf v2 stand „Armenier: Langschwertkämpfer in der Feudalzeit“ in GEGNER und in GEGNER-ERWARTUNG. Regel 7 verweist jetzt auf KERN (Hauptplan) und GEGNER-ERWARTUNG (Wechsel); Regel 10 verlangt „keine Wiederholungen, auch nicht zwischen den Abschnitten“, weil jedes Kapitel einzeln vorgelesen wird. Ein eigener PLAN kann später wiederkommen, wenn die echten Spiele zeigen, dass er fehlt. Bestätigt mit N1 (Inhaber, 04.12.2026). |
| U19 | Auswahllisten: Ist die Liste offen, übernehmen Tab, Enter, Klick und das Verlassen des Felds den markierten Eintrag, auch im leeren Feld. Ohne Suchtext ist nur der gespeicherte Wert markiert; im leeren Feld ist nichts markiert, Pfeil runter beginnt beim ersten, Pfeil hoch beim letzten Eintrag. Text gelöscht + Tab leert das Feld (Pflichtfelder Modus und Position: der alte Wert bleibt) | Inhaber (04.12.2026: Klick auf eine Map in der offenen Liste wählte nichts; der markierte Eintrag soll mit Tab übernommen werden), Claude (Umsetzung) | umgesetzt 04.12.2026 | Fehler vorher: Die Übernahme prüfte zuerst den getippten Text, und ein leeres Feld hieß „löschen“; Klick und Pfeiltasten gingen dort verloren (Map, Völker, Map-Karten-Dialog). Außerdem war im leeren Feld der erste Eintrag markiert, ohne dass Tab ihn übernahm, und der erste Pfeil runter übersprang ihn. Jetzt gilt: Was markiert ist, wird übernommen; was nicht übernommen werden soll, ist nicht markiert. Ein unveränderter Wert löst nichts aus (kein Neuaufbau der Völkerfelder beim Durchtabben des Modus). U1 bleibt: Beim Tippen ist der erste Treffer markiert. Die Maus färbt den Eintrag darunter nur hell (Inhaber), markiert ihn aber nicht: Blau bleibt das, was Tab übernimmt. |
| U20 | Reihenfolge der Aufstellung: Modus → Map → Meine Position → Völker | Inhaber (04.12.2026), Claude (Position unter die Map) | umgesetzt 04.12.2026 | Der Modus bestimmt die Felder darunter (Position, Zahl der Völkerfelder). Die Position steht direkt über „Mein Team“, dessen Beschriftung sie ändert, und erscheint sie beim Wechsel auf 3v3/4v4, springt die Map nicht. „Neues Spiel“ setzt den Cursor weiter in die Map (U8); die Tab-Reihenfolge folgt der Seite. Prompt unverändert. |

### 3.5 Technik

| # | Idee / Annahme | Von | Status | Begründung |
|---|---|---|---|---|
| T1 | Vue.js | Inhaber (Präferenz) | **offen** | Der Prototyp ist bewusst Vanilla-JS in einer Datei: In Claudes Umgebung war keine Vue-Kopie verfügbar (kein Netz), und so ließ er sich vollständig im Browser testen. Die Logik steckt in reinen Funktionen (§5.2) und lässt sich direkt übernehmen. **Empfehlung:** Mit dem Konter-Feature auf Vue 3 ohne Build-Schritt (ESM vom CDN, ein paar Dateien) umsteigen; Vite erst, wenn es wirklich größer wird. Inhaber entscheidet. |
| T2 | Single File, keine Abhängigkeiten außer Google Fonts | Claude | übernommen | Läuft per Doppelklick (file://), über `python3 -m http.server`, über nginx und als Claude-Artifact. |
| T3 | Speicherung in localStorage | Claude | übernommen | Pro Browser. Größe ca. 100–200 KB für die verarbeiteten Daten. Alles in try/catch. |
| T4 | Sprachausgabe: Text in Stücke ≤ 220 Zeichen teilen, längere Sätze möglichst am Komma | Claude | übernommen | Chrome bricht lange Äußerungen teils ab. Bevorzugt werden deutsche Stimmen mit „Natural/Online/Neural“ im Namen (in Edge meist besser als in Chrome). |
| T5 | Robuster Antwort-Parser | Claude | übernommen | Erkennt `##`, `###` mit exaktem Abschnittsnamen und **fette** Überschriften in Großbuchstaben; unbekannte Abschnitte werden angezeigt und vorgelesen, darunter seit Z3 und U16 auch ZEITPLAN, SPRECHTEXT und PLAN aus älteren Antworten. Unterüberschriften wie „### Gegner 1: Mongolen“ und Zwischentitel wie **Start:** bleiben im Abschnitt. „Gegner-Kombi“ und „Gegner-Erwartung“ werden vor „Gegner“ erkannt. |
| T6 | Gehostetes Claude-Artifact zusätzlich zur Datei | Claude | übernommen | Remote-Zugriff. **Einschränkung:** dort sind Abrufe zu anderen Hosts blockiert → Daten nur manuell ladbar, Speicher pro Browser. |
| T7 | App liegt direkt im Projektordner, Unterordner `aoe2-briefing/` aufgelöst, Git-Repository angelegt | Claude, bestätigt von Inhaber | übernommen | `CLAUDE.md` liegt damit im Wurzelverzeichnis. |
| T8 | Stack für die Veröffentlichung: Vue 3 + TypeScript + Vite als statische App, Daten per nächtlichem Job vorverarbeitet, zunächst ohne Backend | Claude | vorgeschlagen (Inhaber: klingt gut, bleibt vorerst Vorschlag) | Umstieg erst nach dem Samstag-Test. Bei Zustimmung ersetzt das die Empfehlung „ohne Build-Schritt“ aus T1 – die galt für rein private Nutzung. Vor der Veröffentlichung: Schriften selbst hosten, Hinweis nach Microsofts Game Content Usage Rules, MIT-Hinweis für aoe2techtree, Impressum/Datenschutz klären. |
| T9 | Weckton (0,7 s) vor jeder Ansage, wenn gerade nichts gesprochen wird; die Sprache beginnt erst danach | Claude (Vorschlag), Inhaber (bestätigt) | übernommen | Das erste Wort wurde verschluckt („Bewohner“ statt „Dorfbewohner“). Die Stimme selbst liefert den Anfang vollständig (geprüft mit Hedda als Datei). **Annahme:** Der Funk-Kopfhörer schläft bei Stille ein. Mit echtem Kopfhörer noch zu bestätigen. |
| T10 | Zeitplan-Hinweise beginnen mit „Minute X“, nur im Ton, nicht in der Anzeige | Inhaber | **entfallen** (Z1) | Claude: X ist die volle Spielminute des Hinweises (10:30 → „Minute 10“), eigene Äußerung, damit „5.“ nicht als „fünfte“ gelesen wird. Das Briefing (SPRECHTEXT) bekommt keine Minute, „Stimme testen“ sagt zur Probe „Minute 8“. |
| T11 | Fällt eine Stimme aus, liest die nächste verfügbare weiter (mit Meldung); Hinweis in den Einstellungen, wenn es keine „Natural“-Stimme gibt | Claude (Vorschlag), Inhaber (bestätigt) | übernommen | Vorher blieb es ohne Meldung still. Greift nur, wenn der Browser den Fehler meldet oder offline ist. |
| T12 | Piper (neuronale Stimme im Browser, offline) als Alternative zur Web Speech API | Claude | zurückgestellt | Ca. 92 MB einmaliger Download und neue Abhängigkeit (gegen T2). Erst, wenn Edge-Stimmen nicht reichen; nach Inhaber’ Test reichen sie (T15). Vor einer Veröffentlichung Lizenz von espeak-ng (GPL) prüfen. |
| T13 | SPRECHTEXT als Zeile „Intro“ über dem Zeitplan, mit Vorlesen/Pause/Weiter (Zeile, Knopf oben und V). Wird ein Zeitplan-Hinweis fällig, pausiert das Intro, der Hinweis kommt, danach geht es weiter | Inhaber (Idee: Intro-Kapitel, Pause bei Hinweisen), Claude (Umsetzung) | übernommen, **auf alle Abschnitte erweitert** (Z1); Zeitplan-Teil entfallen; SPRECHTEXT entfallen (U16), die Zeile mit Vorlesen/Pause/Weiter gilt für alle Kapitel | Claude: Das Intro läuft **nicht** auf der Spieluhr. So ist es schon im Ladebildschirm hörbar, und eine Sprechpause verstellt die Uhr nicht. Der laufende Satz wird noch beendet (Stücke ≤ 120 Zeichen, einzelne lange Sätze bis 220), dadurch wird kein Wort abgeschnitten. Pause = abbrechen und Stelle merken, weil `speechSynthesis.pause()` bei manchen Stimmen unzuverlässig ist; „Weiter“ wiederholt das angefangene Stück. Prompt und Parser unverändert. |
| T14 | Testumgebung in `.venv` (nicht im Git), Playwright fest auf 1.61.0 in `tests/requirements.txt` | Inhaber (Idee), Claude (Umsetzung) | übernommen | Die App selbst braucht weiter nichts davon (T2). Feste Version, weil jede Playwright-Version genau eine Chromium-Version verlangt; 1.61.0 passt zur installierten (1228). Auf Inhaber’ PC ist `python3` nur der Store-Platzhalter, deshalb der Aufruf über `.venv`. |
| T15 | Microsoft Edge ist der Browser für die App, wegen der deutschen „Natural“-Stimmen (z. B. Katja, Conrad) | Inhaber (04.12.2026, in Edge getestet) | übernommen | Edge gibt Webseiten die Online-Stimmen von Microsoft über die Web Speech API, die App wählt sie von selbst (T4). Firefox gibt Webseiten nur die einfachen Windows-Stimmen. Ein Add-on kann dort keine Stimme für Webseiten anmelden (in Chrome geht das über `ttsEngine`), deshalb erreicht ein Piper-Add-on in Firefox die App nicht. Chrome bietet nur „Google Deutsch“. Einschränkung: Die Natural-Stimmen brauchen Internet, offline liest die nächste Stimme weiter (T11). Falls Firefox oder offline nötig wird: NaturalVoiceSAPIAdapter (meldet Microsofts Stimmen bei Windows an, inoffiziell, kann jederzeit ausfallen) oder T12. Die App zeigt den Hinweis auf Edge schon, wenn keine „Natural“-Stimme da ist (T11). |

### 3.6 Externe Prüfung des Prompts (04.12.2026)

Ein anderes LLM hat den Golden-Prompt (`tests/golden/prompt_v2_4v4.txt`) durchgesehen und sieben Punkte nach Wichtigkeit genannt. Claude hat jeden Punkt an Code, Spieldaten und Map-Skript geprüft, Inhaber entscheidet. Umsetzung in §9 P0.

| # | Punkt der Prüfung | Von | Status | Begründung |
|---|---|---|---|---|
| R1 | Vorlesen dauert zu lang und wiederholt sich: nur den SPRECHTEXT automatisch vorlesen, die übrigen Abschnitte auf Tastendruck; sonst wenigstens MEIN TEAM aus dem Ton nehmen | Externe Prüfung | **weitgehend erledigt** mit U16 (kein SPRECHTEXT, kein PLAN, keine Wiederholungen zwischen den Kapiteln: Beispielantwort 401 statt 653 Wörter). Ob ein Schalter „nach Map anhalten“ nötig ist, entscheidet Inhaber nach dem Samstag-Test | Stimmt: Der Testlauf v2 hat ohne KERN 653 Wörter, bei Sprechtempo 1,05 rund 4 bis 4,5 Minuten; der SPRECHTEXT allein (227 Wörter) rund 1,5 Minuten. MAP, PLAN und GEGNER-ERWARTUNG wiederholen Teile des SPRECHTEXTs. MEIN TEAM ist mit 108 Wörtern der längste übrige Abschnitt, enthält aber auch das eigene Volk (§2.1 c). Widerspricht Z1 (Audio für alle Abschnitte). Claude: den Prompt dafür nicht ändern, weil die Abschnitte auch gelesen werden; einfachste Lösung wäre ein Schalter „Nach dem SPRECHTEXT anhalten“, der Rest mit V oder →. Am Samstag mit → überspringen, was stört, und danach entscheiden. |
| R2 | Tempo-Zeile hat ohne ZEITPLAN kaum noch eine Aufgabe: ihr eine geben (Zeitalter-Zwischentitel mit Minute, Dorfbewohner-Ziel je Zeitalter) oder Tempo-Zeile und Regel 8 streichen | Externe Prüfung | **übernommen: streichen** (Z3), umgesetzt 04.12.2026; Regel 8 heißt jetzt „Keine Minuten- oder Uhrzeitangaben“ | Claude riet zuerst zu Dorfbewohner-Zielen statt Minuten (Minuten im Zwischentitel hätten auch den Vertrag mit `check_answer.py` geändert). Inhaber: keine Minuten und keine Zahlen ohne Build-Order, keine Rückwärtskompatibilität nötig → Z3. |
| R3 | Regel 12 widerspricht der Schreibweise der Daten (Schrägstriche wie „10/15/20“ und „Feudal-/Ritter-/Imperialzeit“, Pfeile in den „Ersetzt“-Zeilen, „LP“): Daten gleich vorlesbar schreiben, Regel 12 bleibt als Absicherung | Externe Prüfung | **umgesetzt** 04.12.2026 (D17): Alle 56 deutschen Völkertexte geprüft, Schrägstriche stehen dort nur für „und“ (Zahlen je Zeitalter, Zeitalter-Reihen, „+1 Nahkampf/+1 Durchschlagspanzerung“, einmal „laden/entladen“), Abkürzungen nur „LP“ (33 Völker) und „gg.“ (Birmanen). Regel `HELP_SPEAK`: jede Schrägstrich-Reihe → „a, b und c“, auch über einen Zeilenumbruch nach „/“ hinweg, „LP“ → „Lebenspunkte“, „gg.“ → „gegen“, auch in Gebäudetexten. „Ersetzt“: „Mühle durch Gutshof“, „Haus nicht nötig“. `speakable` nutzt dieselbe Funktion, setzt aber nur bei Zahlenreihen, Reihen mit „Feudal-/“ und „X/+1 Y“ „und“, sonst „oder“ („Flanke oder Pocket“). | Ernster als gemeldet: Die Rückfallregel in `speakable` liest „Feudal-/Ritter-/Imperialzeit“ und „+1 Nahkampf/+1 Durchschlagspanzerung“ mit „oder“ und „Mühle → Gutshof“ als „Mühle, dann Gutshof“, also mit falscher Bedeutung; „LP“ wird buchstabiert. `check_answer.py` sucht Abkürzungen nur im SPRECHTEXT, in den übrigen vorgelesenen Abschnitten nur Pfeile und Schrägstriche. Der Testlauf v2 ist sauber. Umsetzung: eigene Texte direkt ändern („Gutshof ersetzt Mühle“, „Seltenere Einheiten und Gebäude“, „Flanke oder Pocket“ in Regel 6); die deutschen Völkertexte mit wenigen Regeln wie in D16 („LP“ → „Lebenspunkte“, „10/15/20“ → „10, 15 und 20“, „Feudal-/Ritter-/Imperialzeit“ → „Feudal-, Ritter- und Imperialzeit“, „+1 X/+1 Y“ → „+1 X und +1 Y“), nur die Schreibweise, nicht der Inhalt; Rückfallregel in `speakable` an dieselben Muster angleichen; `real_test.py` prüft die VÖLKER-FAKTEN ohne „/“, Pfeile und „LP“; `check_answer.py` sucht Abkürzungen in allen vorgelesenen Abschnitten. Englische Texte später mit eigenen Regeln (U10). |
| R4 | Tiere auf der Map-Karte prüfen: Liquipedia nennt als Jagd zusätzlich Strauße; das Map-Skript als Quelle in die Karte | Externe Prüfung | **kein Handlungsbedarf** (geprüft 04.12.2026) | `AfricanClearing.rms` setzt `#define PH_AFRICAN`. In `F_seasons.inc` ist dort Zebra (1019) die einzige Jagd, Strauße (1026) gibt es nur im Block `PH_DESERT`. Als Nutztiere setzt das Klima Schafe oder Ziegen, wie in der Karte. Raubtiere erzeugt das Skript nicht (M11). Das Skript steht schon als Quelle im Code (`MAP_CARDS.sources`), im Prompt bewusst nicht (M11), damit kein „laut …“ entsteht. |
| R5 | Ein Begriff für dieselben Tiere: Map-Karte „Herdentiere“, Tataren-Bonus „Nutztiere“; in dieselbe Begriffsliste wie die Einheitennamen | Externe Prüfung | **umgesetzt** 04.12.2026 ohne Begriffsliste: Karte und Nomad-Vorlage mit „Nutztiere“, „Beerensträucher“, „Küstenfische“ (Spieltext, vorher „Uferfische“), „Wehrhafte Tiere zum Locken wie Wildschweine“ (vorher „wie Eber“; „Wildschwein“ steht so in den Spieltexten). Geprüft in `key-value-strings-utf8.txt` (de). „Vieh“ bleibt (offizieller Text). | Stimmt und reicht weiter: „Herdentiere“ kommt in den deutschen Spieltexten nicht vor, dort heißt es „Nutztiere“ (Tataren, Kelten) und einmal „Vieh“ (Gurjaras). Ebenso Karte „Beerenbüsche“ gegen Spieltext „Beerenstrauch“ (Gutshof) und „Beerensträucher“ (Gurjaras), Nomad-Vorlage „wehrhafte Tiere“ gegen Karte „Zum Locken (wehren sich wie Eber)“. Umsetzung ohne Begriffsliste: Die eigenen Texte (Karte, Nomad-Vorlage) nutzen die Wörter des Spiels, die offiziellen Texte bleiben. Nebeneffekt: Der Gutshof-Satz zum Beerenstrauch passt dann sichtbar zu „keine Beerensträucher“ in der Karte (R6). Optional „Vieh“ → „Nutztiere“ in `HELP_ALIAS`. |
| R6 | Ballast in den Gebäudetexten: „Bauen Sie …“, Erwähnung der Georgier, fehlender Punkt bei der Weide, deren Text von „Feld“ spricht, Beerensträucher beim Gutshof; auf die Sätze kürzen, die erklären, was das Gebäude tut | Externe Prüfung | Schlusspunkt **umgesetzt** 04.12.2026 (allgemein in `buildingHelp`), sonst **bleibt** | Es sind die offiziellen Texte, schon ohne Kosten, Weiterentwicklungen und Platzhalter (D14). Fehlender Schlusspunkt: allgemein ergänzen. „Bauen Sie“ stört das Modell nicht, der Inhalt (nahe an Rohstoffen bauen) ist nützlich; die Georgier stimmen (gemeinsames Gebäude); „Feld“ ist harmlos (D14); die Beeren deckt R5 zusammen mit Regel 3 ab. Kürzen hieße eine gepflegte Liste für über 40 Gebäude in zwei Sprachen. Erst angehen, wenn eine echte Antwort den Ballast aufgreift. |
| R7 | Kleinkram: „Infanterie“ und „Infanterieeinheit“ gemischt, ebenso „flämischer“ und „Flämischer“; Inka 15/20/25/30 % | Externe Prüfung | **kein Handlungsbedarf** | „Infanterieeinheit“: entschieden in D16 (steht so in den Spieldaten). Falls doch gewünscht: zwei Einträge in `HELP_ALIAS` (Einzahl, Mehrzahl), die Sätze bleiben grammatisch. „Flämischer“ steht nicht im Prompt: „flämischer Milizsoldat“ (Einheit im Fließtext, klein wie im Spiel, ebenso „berittener Tribok“) und „Flämische Revolution“ (Name einer Technologie) sind richtig, für die Sprachausgabe ist die Schreibung ohnehin egal. Groß steht nur „Geflügelter Husar“, weil die Angleichung (D11) nur für Namen aus `NAME_FIX` greift. Inka: bestätigt in D15. |

### 3.7 Nachtrag zum Prompt (04.12.2026)

Ein Nachtrag (`Claude Code Nachtrag AoE2 Prompt.md`, Review vom 04.12.2026) soll Lücken schließen, die mit U16 bis U18 und Z3 entstanden sind. Sein Beispielspiel: 2v2 auf Arena, Türken und Birmanen gegen Böhmen und Bengalen. Claude hat jeden Punkt an Code, echten Daten (festes aoe2techtree-Commit, §8) und Map-Skripten geprüft; die Skripte wurden nur gelesen (G3). Inhaber hat über N1, N4 und N8 entschieden. Umsetzung in §9 P0.

Begriffe: „Map“ ist die Spielkarte, die ein Map-Skript erzeugt (z. B. Arena). „Map-Karte“ ist der kurze, geprüfte Steckbrief einer Map, den die App in den Prompt setzt (M1, M11): eingebaut in `MAP_CARDS` oder als eigene Notiz aus dem Dialog. „Map ohne Karte“ heißt also: Für diese Map gibt es keinen Steckbrief. Das gilt heute für alle Maps außer African Clearing, solange keine eigene Karte gespeichert ist. Der Begriff ist doppeldeutig, weil „Karte“ auch „Map“ heißt. Ein neuer Name (z. B. „Map-Steckbrief“) beträfe Oberfläche, Prompt und Tests und ist **offen**.

| # | Punkt des Nachtrags | Von | Status | Begründung |
|---|---|---|---|---|
| N1 | Den Hauptplan sprechen: KERN vorlesen (als erstes Kapitel, ohne Abkürzungen), neuer Abschnitt PLAN nach MEIN VOLK mit genau vier Stichpunkten („Dunkle Zeit:“, „Feudalzeit:“, „Ritterzeit:“, „Imperialzeit:“), Regel 7 dazu anpassen | Nachtrag | **zurückgestellt** (Inhaber, 04.12.2026: warten, bis es jemand vermisst); gilt für den PLAN und für das Vorlesen des KERNs | Der Befund stimmt: Der Plan steht nur in der KERN-Zeile „Plan“ (§2.1 f), und der KERN wird nicht vorgelesen (Z1, §5.5). Wer nur zuhört, hört den Plan nie, und einen Weg durch die Zeitalter gibt es nirgends. Claude riet zu beidem vor Samstag. Inhaber bleibt bei U18: Der PLAN kommt zurück, wenn die echten Spiele zeigen, dass er fehlt. Beim Samstag-Test notieren (§9 P0). Falls später umgesetzt: Regel 10 braucht eine Ausnahme für den KERN, denn er fasst zusammen und wiederholt deshalb. Gesprochener Titel „Kurzfassung.“ statt „Kern.“. Der Stichpunkt „Dunkle Zeit:“ nennt das Ziel dieses Zeitalters, nicht die Schritte unter **Start:**. Vertrag (§5.4): Parser (PLAN ist heute ein unbekannter Abschnitt, T5), `SEC_ORDER`, `SEC_TITLES`, `check_answer.py` (Abschnittslisten, KERN unter den vorgelesenen Abschnitten), Beispielantworten, Golden-File. |
| N2 | Map ohne Karte: Ohne MAP-KARTE verlangt das Format nur einen Stichpunkt mit dem Map-Typ, dann **Start:**. Mindestangaben je Map um „Startmauern“ erweitern, Map-Zeile z. B. „Arena (Land, Startmauern)“ | Nachtrag | **offen** (Inhaber entscheidet; Empfehlung Claude: vor Samstag) | Der Befund stimmt: Das Format verlangt „höchstens 4 Stichpunkte … zum Beispiel wo das Dorfzentrum hinkommt“, Regel 3 erlaubt ohne Karte aber nur den Map-Typ (M12). Ergänzungen Claude: (a) Land Nomad, Steppe und Nomad haben keine Karte, aber einen Nomad-Start und damit eine START-VORLAGE. Der Formattext muss deren Schritte behalten. (b) Regel 3 auf „nur die Angaben der Map-Zeile in SPIEL“ ändern, sonst verbietet sie die Startmauern. (c) Mauertyp statt ja/nein, denn eine Palisade hält einen Angriff in der Feudalzeit nicht auf. Skripte (gelesen 04.12.2026): Arena und Fortified Clearing setzen `WALL_ENABLE` und binden `includes/walls.inc` ein (Steinwall, Objekt 117, ein Ring um jeden Spieler, Abstand 20 bzw. 16). Fortress setzt `create_object WALL` je Spieler (Typ ungeprüft). Hill Fort, Hideout, Budapest und Lombardia liegen als `.rms2` vor; eine einfache Suche fand dort keine Mauern, das Format ist ungeprüft. |
| N3 | Map-Karte Arena: Entwurf mit Fakten, Bewährtem und drei offenen Fragen (Tore? Teampartner gemeinsam ummauert? Rohstoffe innerhalb der Mauern?); erst nach Klärung verwenden | Nachtrag | **zurückgestellt**, bis Inhaber die korrigierte Karte prüft; nicht vor Samstag | Skript gelesen (`Arena.rms`, `includes/walls.inc`, 04.12.2026): Steinwall (Objekt 117, im Spieltext „Steinwall“), ein Ring im Abstand 20 um jeden Spieler einzeln (`set_place_for_every_player`). **Keine Tore:** In beiden Dateien kommt „gate“ nicht vor. Offen bleibt, ob sich die Ringe von Teampartnern berühren (hängt von der Platzierung ab) und welche Rohstoffe innerhalb liegen (`starting_resources.inc` u. a., nicht geprüft). Korrekturen am Entwurf: „keine Hügel“ ist falsch (`create_elevation 5` auf `FOREST_EDGE`, also Hügel am Waldrand). „Reliquien … entscheiden das späte Spiel“ ist eine Einschätzung und gehört unter „Bewährt“. Bis dahin bringt N2 die wichtigste Angabe (Startmauern) auch ohne Karte in den Prompt. Die App liest keine installierten Maps: Ein Skript kommt nur von Hand über den Dialog hinein (M2), das Skript für den Spielordner ist zurückgestellt (M7). Die Skripte liest Claude bei der Entwicklung, nur lesend. |
| N4 | Konter nur mit Einheiten und Technologien, die das jeweilige Volk hat; dazu die Fehlt-Liste prüfen | Nachtrag | **übernommen** als Regel (Inhaber, 04.12.2026); die Lücke in den Daten bleibt bis zum KONTER-CHECK (§10.6) | Das Beispiel stimmt: Die Türken haben laut Daten nur den Speerkämpfer, also weder Pikenier noch Hellebardier gegen die Elefanten der Bengalen. „Prüfe die Fehlt-Liste“ reicht aber nicht: „Fehlt“ nennt nur, was mindestens 60 % der Völker haben, „Seltener“ nur, was höchstens 40 % haben (D5). Dazwischen liegen 8 Einheiten, darunter typische Konter: Belagerungsramme (32 von 56), Berittener Bogenschütze (31), Husar (30), Arbalestenschütze (30), Schwerer berittener Bogenschütze (27), Schwerer Brander (25), Belagerungskanone (25), Handkanonier (23). Ob ein Volk sie hat, steht nicht im Prompt. Wortlaut als Zusatz zu Regel 5: „Konter nur mit Einheiten und Technologien, die das jeweilige Volk laut VÖLKER-FAKTEN hat: nichts, was bei ihm unter „Fehlt“ steht.“ |
| N5 | „Ersetzt“ auch für Einheiten-Linien, z. B. Rammbock und Sturmbock bei den Bengalen | Nachtrag | **offen** (Empfehlung Claude: vor Samstag, zusammen mit Datenformat v4 aus N8) | Mit echten Daten geprüft: Rammbock (52 von 56 Völkern) und Sturmbock (51) fehlen genau Bengalen, Draviden, Gurjara und Hindustanern. Gepanzerten Elefanten und Belagerungselefanten haben genau diese vier. Die Belagerungsramme (32) steht ohnehin nicht unter „Fehlt“. Zweiter Fall: Die Römer haben den Legionär (nur Römer) statt Zweihandschwertkämpfer und Elitekämpfer (aus `data.json`, Baumdateien noch prüfen). Schreibweise: Die Notation im Nachtrag nutzt Pfeile (gegen R3), und „X durch Y“ wird mit Einheiten ungrammatisch („durch Gepanzerter Elefant“). Deshalb für alle Einträge „Y statt X“: „Gutshof statt Mühle“; bei den Hunnen bleibt „Haus nicht nötig“. `REPLACED` braucht dafür mehrere Ersatz-IDs je Eintrag. Kriterium wie D13: nur, wo eine Einheit an die Stelle einer Standard-Linie tritt. |
| N6 | 2v2: UNSERE KOMBI und GEGNER-KOMBI mit 1 bis 3 statt 2 bis 4 Stichpunkten. 1v1: ohne Team-Abschnitte und ohne „Teamboni“ in den Regeln | Nachtrag | 2v2: **offen** (Empfehlung Claude: übernehmen). 1v1: **schon umgesetzt** (U14, U17), „Teamboni“ bleibt in Regel 1 | `buildPrompt` lässt im 1v1 VERBÜNDETE und beide Kombis weg (dafür MATCHUP), ebenso den Teamboni-Satz; das ist in den Tests abgesichert. „Teamboni“ nicht aus Regel 1 nehmen: Ein Teambonus gilt auch für das eigene Volk, also auch im 1v1. `check_answer.py` prüft die Zahl der Stichpunkte in den Kombis nicht, die Änderung betrifft also nur den Prompt. |
| N7 | Regel 10: Jeder Abschnitt ist für sich verständlich, keine Verweise wie „siehe oben“, keine Pronomen, die sich auf andere Abschnitte beziehen | Nachtrag | **offen** (Empfehlung Claude: übernehmen) | Folgt aus Z1, weil jedes Kapitel einzeln vorgelesen und wiederholt wird. Ergänzung Claude: Namen dürfen sich wiederholen, Inhalte nicht. |
| N8 | Vorzeichen vorlesbar: „50 % günstiger“, „100 Holz weniger“, „25 % weniger Bonusschaden“. Regel 12 um „keine Plus- und Minuszeichen, sondern ‚mehr‘ und ‚weniger‘“ ergänzen | Nachtrag | **übernommen**, vor Samstag (Inhaber, 04.12.2026) | Gezählt in den 56 deutschen Völkertexten: Minus vor Prozentwerten 43-mal (29 Völker), davon einmal als Halbgeviertstrich (Bengalen „–25 % Bonusschaden“); Minus vor Rohstoffmengen 7-mal (6 Völker), davon zweimal Halbgeviertstrich (Chinesen „–50 Holz und –200 Nahrung“); Plus vor Prozentwerten 72-mal (42 Völker), vor Rohstoffmengen 11-mal (9 Völker); übrige Pluszeichen („+1 Angriffsstärke“, „+2 Sichtweite“) 132-mal. Gefährlich ist vor allem der Halbgeviertstrich: Manche Stimmen überspringen ihn, dann kippt die Bedeutung. Umsetzung wie R3, nur die Schreibweise, in `HELP_SPEAK`: Minus und Halbgeviertstrich vor Prozentwerten und Rohstoffmengen werden zu „weniger“ („kosten -50 % Nahrung“ → „kosten 50 % weniger Nahrung“, „-100 Holz“ → „100 Holz weniger“). Plus vor Prozentwerten wird zu „mehr“ oder entfällt, wo „schneller“ es schon sagt („um +40 % schneller“ → „um 40 % schneller“); das gilt auch für Reihen wie „+10, 15 und 20 % Lebenspunkte“. Plus vor Rohstoffmengen wird zu „mehr“. Die übrigen Pluszeichen bleiben, „plus 2 Sichtweite“ wird richtig gesprochen. Alle geänderten Zeilen der 56 Völker zum Durchsehen ausgeben. Rückfall in `speakable` für die Antwort: Halbgeviertstrich und Minus vor Ziffern nach einem Leerzeichen werden zu „minus“. Prüfungen: `real_test.py` (VÖLKER-FAKTEN ohne Vorzeichen vor Prozentwerten und Rohstoffmengen), `check_answer.py` (vorgelesene Abschnitte ebenso). Datenformat v4, danach einmal „Jetzt aktualisieren“ (wie D17). |
| N9 | Offen aus dem vorigen Review: Strauße und Raubtiere auf African Clearing, ein Begriff für Nutztiere, Ballast in Gebäudetexten, Inka-Rabatt, „Infanterie“ und „Infanterieeinheit“, „flämischer“ | Nachtrag | **schon erledigt** | R4 (Skript: nur Zebras, keine Raubtiere), R5 („Nutztiere“), R6 (bleibt, nur der Schlusspunkt), D15 (Inka bestätigt), R7 und D16 (bleibt). |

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
4. ~~Spielgeschwindigkeit 1,7 (G10)~~ – entfällt mit der Spieluhr (Z1).
5. **Bestätigt 03.12.2026:** RMS-Pfad (M3), siehe §4.4.
6. **Weitgehend bestätigt 03.12.2026:** Hilfetext-ID = `LanguageNameId + 21000` – vorhanden für 247 von 255 Einheiten, alle 40 Gebäude und alle 201 Techs. Geprüft ist das Vorhandensein der IDs, inhaltlich nur der Husar (5661 → 26661). Deutsche Formulierung dort: „Außergewöhnlich wirksam gegen …“ / „Schwach gegen …“.

### 4.4 Lokale Spieldateien (geprüft am 03.12.2026, nur gelesen)
- Spielordner (Steam-Standard): `…/steamapps/common/AoE2DE/resources/`
- **Map-Skripte:** `_common/drs/gamedata_x2/*.rms`, 180 verschiedene Dateien, 31 davon über 150 KB. 41 der 51 Maps der App sind unter ihrem Namen vorhanden. Nicht unter dem Namen gefunden: Acropolis, Budapest, Golden Pit, Hideout, Hill Fort, Lombardia, MegaRandom, Scandinavia, Steppe, Valley (andere Dateinamen noch nicht geprüft). Budapest, Hideout, Hill Fort und Lombardia liegen als `budapest.rms2`, `hideout.rms2`, `hillfort.rms2` und `lombardia.rms2` vor (gefunden 04.12.2026, Format ungeprüft).
- **Startmauern** (geprüft 04.12.2026, N2): `includes/walls.inc` setzt bei `WALL_ENABLE` einen Ring aus Steinwall (Objekt 117) um jeden Spieler, ohne Tore. Genutzt von `Arena.rms` (Abstand 20) und `fortified_clearing.rms` (Abstand 16). `Fortress.rms` setzt Mauern selbst (`create_object WALL`).
- **Größe:** `Arena.rms` 937 KB (davon 886 KB `LAND_GENERATION` mit 3774 × `create_land`), `Arabia.rms` 53 KB, `Black_Forest.rms` 46 KB, `Gold_Rush.rms` 23 KB.
- **Includes:** Die Skripte binden gemeinsame Dateien ein (`#include_drs includes/….inc`). Bei Arena stehen Gold und Stein nur dort (`starting_resources.inc`, `remote_resources.inc`), nicht im Skript selbst. Auch Jagd, Schafe, Raubtiere und Reliquien haben eigene Includes. Der RMS-Prompt der App sieht nur die eine Datei.
- **Texte:** `de|en/strings/key-value/key-value-strings-utf8.txt`, Zeilen `<id> "<text>"`, in beiden Sprachen dieselben IDs (19 680).
  - Map-Namen: für alle 51 Maps der App deutsch und englisch, z. B. 10878 „Schwarzwald“/„Black Forest“, 10883 „Goldrausch“/„Gold Rush“. Manche Namen kommen mehrfach vor („Fortress“ ist z. B. auch der Name 5187/14187), daher über geprüfte IDs zuordnen.
  - Kurzbeschreibungen (ein Satz, „<Map> - …“) für 47 der 51 Maps, z. B. 30111 Arena. Keine gefunden für Alpine Lakes, Hill Fort, Kilimanjaro, Socotra.

---

## 5. Ist-Stand: index.html (Prototyp 0.1)

### 5.1 Starten
- In **Microsoft Edge** öffnen (T15, wegen der „Natural“-Stimmen): Rechtsklick auf `index.html` → „Öffnen mit“ → Microsoft Edge (ein Doppelklick öffnet den Standardbrowser), **oder** im Ordner `python3 -m http.server 8000` → `http://localhost:8000` in Edge, **oder** per nginx ausliefern (Raspi).
- Erster Start: oben „Keine Völkerdaten“ → klicken → „Jetzt aktualisieren“.

### 5.2 Aufbau des Skripts (Abschnitte im `<script>`)
| Abschnitt | Inhalt | Rein (ohne DOM)? |
|---|---|---|
| Konstanten | `SOURCES`, `LS` (localStorage-Schlüssel), `DEFAULTS`, `MAPS`, `FALLBACK`, `EXTRA`, `MODES` | – |
| Helfer | `norm` (klein, ohne Akzente, ß→ss), `mapKey`, `store` (localStorage mit try/catch), `fmt`, `copyText` (Clipboard + execCommand-Fallback), `andList`, `slashes` (Schrägstrich-Reihen vorlesbar, R3) | ja |
| Daten | `cleanText`, `cleanName`, `buildingHelp`, **`processTechtree(data, strs, source)`** (mit `HELP_SPEAK`, D17), `diffData`, `detectLang` | **ja** |
| Zustand | `settings`, `civData`, `cards`, `game` | – |
| Optionen | `civOptions`, `mapOptions`, `ownLabels(n, pos)` | weitgehend |
| Combobox | `makeCombo(root, cfg)` – Tastatur-Combobox mit ARIA | DOM |
| Aufstellung | `rebuildTeams`, `updateFlags` | DOM |
| Prompt | **`buildPrompt()`**, `promptWarnings`, `copyPrompt`, `newGame` | buildPrompt liest nur Zustand |
| RMS | **`rmsPrompt(name, txt)`**, `guessMapName` | ja |
| Antwort | **`parseAnswer`**, `sectionId`, `md` (Mini-Markdown), `renderBrief` (Reihenfolge `SEC_ORDER`, Titel `SEC_TITLES`) | Parser: ja |
| Sprache | `speakable`, `chunks`, `tts` | teils |
| Vorlesen | `reader` (Kapitel, Pause/Weiter, Sprünge) | DOM |
| Datenstand | `dataAgeDays`, `renderStatus`, `updateOnline`, `loadFiles`, `applyData` | – |
| Dialoge | Map-Karten, Einstellungen, Hilfe, Daten | DOM |

### 5.3 Gespeicherte Daten (localStorage)
- `aoe2b.data.v1` (Schlüssel bleibt, Inhalt Format 3): `{v:3, source, fetchedAt (ISO), langs:['de','en'], civs:{<Key>:{key, de:{name, help, replaced:[{from[], to, none?}], missing:[{n, sea?, grp?}], rare:[{n, sea?}], buildings:[{n, text, sea?}]}, en:{…}}}}` – `sea` = Seekrieg, `grp` = Bündel, `none` = nichts tritt an die Stelle (D13, D14, D17)
- `aoe2b.settings.v1`: `{lang, level, voice, rate, autoSpeak, autoUpdate}` – ältere Schlüssel (`speed`, `coachVoice`, `feudal`, `castle`) werden beim Laden ignoriert und beim nächsten Speichern verworfen
- `aoe2b.cards.v1`: `{<mapKey>: {name, text, updatedAt}}` (`mapKey` = Name klein, nur a–z0–9)
- `aoe2b.game.v1`: `{map, mode, pos:'flank'|'pocket', own:[civKey|Freitext], enemy:[…]}` – `own[0]` ist immer „Ich“
- `aoe2b.answer.v1`: letzte eingefügte Antwort

### 5.4 Prompt ↔ Parser – der „Vertrag“
**Beides immer gemeinsam ändern.** Der Prompt verlangt genau diese Überschriften in dieser Reihenfolge:

`## KERN` (3 Zeilen `Map:`, `Plan:`, `Achtung:`, nur Anzeige) · `## MAP` (höchstens 4 Stichpunkte Fakten und Folgerungen, dann Zwischentitel **Start:** mit den Schritten der START-VORLAGE, falls es eine gibt, und zuletzt der Erinnerung ans Dorfzentrum; S4) · `## MEIN VOLK` (3 bis 5 Stichpunkte) · `## VERBÜNDETE` (### pro Volk) · `## UNSERE KOMBI` · `## GEGNER` (### pro Volk) · `## GEGNER-KOMBI` · `## GEGNER-ERWARTUNG` (zuletzt „Wenn …, dann …“). Im 1v1: KERN, MAP, MEIN VOLK, GEGNER, `## MATCHUP`, GEGNER-ERWARTUNG (U16 bis U18). Kein SPRECHTEXT, kein PLAN, kein ZEITPLAN; kommt doch einer, ist er ein unbekannter Abschnitt (T5). Der Prompt verbietet Minuten- und Uhrzeitangaben in allen Abschnitten (Z3).

Weitere Teile des Prompts: Rolle und Niveau → SPIEL (Modus, Map, Position, Teams) → MAP-KARTE → START-VORLAGE (nur bei Nomad-Start) → VÖLKER-FAKTEN (Hilfetext, Gebäude + „Aus dem Tech Tree abgeleitet“) → REGELN (1. Völkerfakten nur aus den Daten; 2. ohne Daten nachschlagen oder „(ungeprüft)“; 3. Map-Fakten nur aus der Karte; 4. Start aus der Vorlage bzw. nur die Erinnerung; 5. allgemeines Wissen erlaubt; 6. Position, Flanke oder Pocket nur ab 3v3, Teamboni; 7. machbar: ein Hauptplan im KERN, Wechsel in GEGNER-ERWARTUNG; 8. keine Minuten; 9. Deutsch, Namen wie in den Fakten; 10. Stil: Stichpunkte, keine Wiederholungen auch zwischen Abschnitten, keine Quellenverweise, keine Absicherungen – siehe U11; 11. „Update: …“; 12. alles außer KERN wird vorgelesen) → AUSGABEFORMAT.

### 5.5 Vorlesen (Kapitel)
- Kapitel = die angezeigten Abschnitte in Anzeigereihenfolge (U17); KERN wird nicht vorgelesen. Jedes Kapitel beginnt mit seinem Titel als eigenem Satz („Map.“, „Mein Volk.“, „Gegner-Kombi.“ …), unbekannte Abschnitte mit ihrer eigenen Überschrift, Text ohne Überschrift ohne Titel. Ein Klick auf ein Kapitel liest es (noch einmal) vor.
- Die Texte werden in Stücke ≤ 120 Zeichen geteilt (einzelne lange Sätze bis 220), immer nur ein Stück steht in der Warteschlange. Pause = abbrechen und Stelle merken (T13), Weckton vor dem ersten Stück (T9).
- Anzeige: Zeile mit Kapitel, aktuellem Stück und Aktion, darunter die Kapitel als Knöpfe (erledigt durchgestrichen, aktuelles hervorgehoben).

### 5.6 Tastenkürzel
Tippen + Tab/Enter (übernehmen und weiter) · Pfeiltasten (in der Liste markieren, Tab/Enter übernimmt; U19) · Esc (Liste schließen/zurücksetzen, Dialog schließen, Vorlesen anhalten) · **Strg+Enter** Prompt kopieren · **Alt+N** Neues Spiel · **V** Briefing vorlesen/pausieren/weiterlesen · **←/→** voriges/nächstes Kapitel · **F** Fokusmodus. Einzeltasten wirken nicht in Eingabefeldern und nicht, wenn ein Knopf fokussiert ist.

### 5.7 Bekannte Grenzen des Prototyps
- Die automatischen Tests nutzen nachgebaute Daten. Mit echten Daten wurde bisher nur der Abruf samt Listen einmalig geprüft (03.12.2026).
- Die Heuristik für fehlende Upgrades kann bei echten Daten Rauschen liefern (z. B. versteckte Techs, die die meisten Völker „haben“).
- Völkerboni (z. B. „+20 % TP“) stehen nur als Text im Prompt, sie werden nicht verrechnet.
- Map-Liste ist eine Momentaufnahme und kennt nur englische Namen (M8).
- Nur eine eingebaute Map-Karte (African Clearing, M11). Ohne Karte enthält der Prompt nur den Hinweis „Keine geprüfte Map-Karte vorhanden.“ (M12), dann besteht MAP nur aus dem Map-Typ und der Erinnerung. Map-Typen sind eine Momentaufnahme (M10).
- Start-Vorlage nur für Nomad-Starts (S4).
- Der Plan wird nicht vorgelesen: Er steht nur in der KERN-Zeile „Plan“, und der KERN ist still (N1).
- „Fehlt“ (mindestens 60 % der Völker) und „Seltener“ (höchstens 40 %) lassen eine Lücke: Ob ein Volk eine Einheit hat, die 40 bis 60 % der Völker haben (u. a. Husar, Arbalestenschütze, Handkanonier, Belagerungsramme), steht nicht im Prompt (N4). Das schließt erst der KONTER-CHECK (§10.6).
- Die Vorlese-Regeln für Völkertexte (R3) gibt es nur auf Deutsch; englische Texte bleiben unverändert (U10).
- Gute Stimmen gibt es nur in Edge (T15), und sie brauchen Internet. Firefox bietet nur die einfachen Windows-Stimmen, Chrome „Google Deutsch“, Chrome unter Linux teils gar keine deutsche Stimme.

---

## 6. Erfahrungen aus der Entwicklung (Fallstricke)
- **`input.select()` fokussiert in Chrome das Feld.** Ein verzögertes `setTimeout(select)` im focus-Handler führte zu einem Fokus-Pingpong zwischen zwei Feldern und verschluckte bei schnellem Tippen Buchstaben. Lösung: synchron im focus-Handler markieren, bei Mausfokus zusätzlich im mouseup (mit preventDefault).
- **Combobox: Auswahl vor Text prüfen.** `commit()` wertete zuerst den getippten Text aus; im leeren Feld bedeutete das „löschen“, ein Klick oder Pfeiltasten-Eintrag ging verloren. Die Tests tippten immer erst und fanden es nicht. Lösung: Der markierte Eintrag der offenen Liste gewinnt (U19); Tests wählen auch im leeren Feld.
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
- `tests/make_fixture.py <ordner>` erzeugt nachgebaute Daten im geprüften Schema: 12 Völker plus 1 Antike-Volk zum Herausfiltern, Einheiten/Gebäude/Techs mit `LanguageNameId`, Hilfetexte DE/EN mit `<br>\n`, `<b>`, `•`, Namen mit Umbruch („Elite-<br>\nSteppenreiter“), deutsche Bonustexte mit Schrägstrich-Reihen, Umbruch nach „/“ und „LP“, Gebäudetext ohne Schlusspunkt (R3, R6).
- `tests/run_test.py <app-ordner> <fixture-ordner> <screenshot-ordner>`: Playwright (Python, Chromium). Leitet die GitHub-URLs auf die Testdaten um und blockiert Fonts. **139 Prüfungen**, u. a.:
  - Datenverarbeitung: fehlende/seltene Einträge, Bereinigung, Antike-Filter, Format v3, vorlesbare Völkertexte (nur Deutsch), Schlusspunkt im Gebäudetext
  - Tastaturfluss 3v3 in der Reihenfolge Modus, Map, Position (U20), Positionslabels, Prompt-Inhalt (Regeln, keine Tempo-Zeile, keine Minuten, Kapitel-Überschriften im Ausgabeformat), Moduswechsel auf 2v2 (keine Position, alle Team-Kapitel) und 1v1 (Matchup statt der Kombis)
  - Map-Typ in der Map-Zeile, eingebaute Karte (African Clearing) mit den Wörtern des Spiels, Rückfall ohne Karte, Seekriegs-Filter nur auf Land-Maps, Nomad-Vorlage mit vier Schritten, keine Vorlage für andere Maps (S4)
  - Mausauswahl, Esc, Map-Karte samt RMS-Prompt
  - Auswahlliste (U19): im leeren Feld nichts markiert, Tab übernimmt dann nichts; Klick wählt Map und Volk im leeren Feld; Pfeil runter beginnt oben, Tab übernimmt den markierten Eintrag; gelöschter Text leert die Map, beim Modus bleibt der alte Wert; Maus färbt hell, wählt aber nichts
  - Beispielantwort (2v2): KERN, Abschnitte und Kapitel in der Reihenfolge von U17, **Start:** im Abschnitt MAP, kein Sprechtext, keine Spieluhr
  - Beispielantwort 4v4 (`tests/golden/antwort_4v4.md`): Antwortprüfung (`check_answer.py`) und vollständige Erkennung; der alte Testlauf v2 fällt bei der Antwortprüfung durch
  - Robustheit des Parsers (fette Überschriften, Gegner-Kombi vor Gegner, ZEITPLAN, SPRECHTEXT und PLAN als unbekannte Abschnitte), Neues Spiel, Reload/Persistenz, englische Namen
  - Tempo entfallen: keine Felder, alte Werte weder im Prompt noch gespeichert (Z3)
  - Fallback bei blockiertem Abruf mit manuellem Laden und Spracherkennung
  - Altersfarben (10 und 30 Tage)
  - Mobil 390 px ohne horizontales Scrollen
  - Sprachausgabe mit nachgebauter Speech-API: Weckton, Ausweichstimme, Textaufbereitung (Pfeile, Pausen, Schrägstrich-Reihen und „LP“ wie R3, sonst „oder“), Stopp, Kapitel (Einfügen, Pause/Weiter, ←/→, Klick, KERN still, ganzes Beispiel mit allen Kapitelüberschriften) (nicht geprüft: echter Klang und echter Kopfhörer)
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
- **Echte Daten:** `tests/get_real.py tests/real` lädt einen festen Stand von aoe2techtree (Commit im Skript, Update 188329), `tests/real_test.py . tests/real tests/shots` prüft damit in **32 Prüfungen** Namen (kein Bindestrich vor Kleinbuchstaben, keine Wortteile, keine Kürzel), Ersetzt (samt „Haus nicht nötig“), Gebäude, Zeitalter, Bündel, Seekriegs-Markierung, vorlesbare deutsche Völker- und Gebäudetexte aller 56 Völker (kein „/“, „LP“, „gg.“, Schlusspunkt; R3, R6), baut den Prompt für das Beispielspiel aus Prompt v2 (4v4, African Clearing, ohne Seekriegs-Einträge), prüft dort die VÖLKER-FAKTEN ohne „/“, Pfeile und „LP“, vergleicht ihn mit dem Golden-File `tests/golden/prompt_v2_4v4.txt` (neu schreiben: `--update-golden`) und schreibt `real_civs.json` und `prompt_real_4v4.txt` zur Sichtprüfung. Braucht einmal Netz; `tests/real/` ist nicht im Git.
- Läuft die Ausgabe nicht direkt in ein Konsolenfenster (z. B. Git Bash, Pipe), vorher `PYTHONIOENCODING=utf-8` setzen, sonst brechen die Tests bei Ausgaben mit Pfeilen ab (beobachtet 04.12.2026 unter Git Bash).

---

## 9. Roadmap

### P0 – Roadmap bis Samstag (05.12.2026)

Erledigt: echte Daten geladen und geprüft (03.12.2026: 56 Völker, Listen nach D10 gefüllt, 5 bis 33 fehlende Einträge je Volk); `era`, CORS und RMS-Pfad geprüft; der Faktor 1,7 entfällt mit der Spieluhr (Z1).

**Freitag, 04.12.** – Alle Pakete ändern den Prompt. Sie kamen in einem Durchgang, damit das Golden-File nur einmal neu geschrieben und durchgesehen wird. **Erledigt am 04.12.2026**, alle Tests grün (124 und 32):
1. ~~**Inhaber:** Z4 entscheiden~~ – entschieden mit U16 und S4: kein SPRECHTEXT mehr, die Erinnerung ans Dorfzentrum ist der letzte Stichpunkt unter **Start:** im Abschnitt MAP.
2. ~~**Claude – Kapitel statt SPRECHTEXT und PLAN (U16 bis U18, S4)**~~ – neu dazugekommen: Ausgabeformat, Parser, Anzeige, Vorlesen, Beispielantworten, `check_answer.py`; Nomad-Vorlage gekürzt, Vorlage „Standard Land“ entfernt.
3. ~~**Claude – ohne Minuten (Z3)**~~ – Tempo-Zeile, Tempo-Felder und Z2 samt Tests entfernt; Regel 5 ohne „typische Timings“; Regel 8 „keine Minuten- oder Uhrzeitangaben“; Beispiel in Regel 10 und „Stimme testen“ ohne Minuten. Der Trennsatz entfällt mit dem SPRECHTEXT.
4. ~~**Claude – vorlesbare Daten (R3)**~~ – eigene Texte ohne Schrägstriche und Pfeile, Regeln für die deutschen Völker- und Gebäudetexte, `speakable` mit denselben Mustern; Datenformat v3 (D17).
5. ~~**Claude – Begriffe und Schlusspunkt (R5, R6)**~~ – Karte und Nomad-Vorlage mit den Wörtern des Spiels, Schlusspunkt in Gebäudetexten.
6. ~~**Claude – Prüfungen und Abschluss**~~ – `check_answer.py` und `real_test.py` erweitert, Golden-File neu geschrieben, plan.md nachgezogen.

**Freitag, 04.12. – Nachtrag (§3.7)** – Prompt und Datenformat ändern sich erneut. Deshalb wieder alles in einem Durchgang, damit die Golden-Files nur einmal neu geschrieben und durchgesehen werden:
7. **Inhaber:** über N2 (Map ohne Karte, Mauertyp in der Map-Zeile), N5 (Ersetzt für Einheiten), N6 (2v2: Kombis mit 1 bis 3 Stichpunkten) und N7 (Abschnitte für sich verständlich) entscheiden. Empfehlung Claude: alle vier mitnehmen. N1 und N3 warten bis nach Samstag.
8. **Claude – Vorzeichen (N8):** Regeln in `HELP_SPEAK` für Minus, Halbgeviertstrich und Plus vor Prozentwerten und Rohstoffmengen; die geänderten Zeilen aller 56 Völker als Liste zum Durchsehen; Rückfall in `speakable`; Regel 12 ergänzen.
9. **Claude – Konter-Regel (N4):** Zusatz zu Regel 5. Die Lücke bei Einheiten, die 40 bis 60 % der Völker haben, bleibt bis §10.
10. **Claude – was Inhaber in Schritt 7 bestätigt.**
11. **Claude – Prüfungen und Abschluss:** Datenformat v4; `real_test.py` und `check_answer.py` erweitern (Vorzeichen, bei N5 die Ersetzt-Zeilen von Bengalen und Römern); Golden-File 4v4 neu schreiben; ein zweites Golden-File für das Beispielspiel des Nachtrags (2v2 Arena: Türken und Birmanen gegen Böhmen und Bengalen); plan.md nachziehen.

**Freitagabend – Inhaber prüft**
12. Die Golden-Files `tests/golden/prompt_v2_4v4.txt` (U14) und das neue für 2v2 Arena, besonders das Ausgabeformat (U16 bis U18), die vorlesbaren Völkertexte (R3, N8: Liste der geänderten Zeilen) und die Konter-Regel (N4).
13. Die offenen Sichtprüfungen: Map-Karte African Clearing (M11), Map-Typen (M10), Nomad-Vorlage mit vier Schritten (S2, S4), „Fehlt“ und „Seltener“ für 3–4 bekannte Völker (D5).
14. Vorbereitung am Spiel-PC: **„Jetzt aktualisieren“ ist Pflicht** (Datenformat v4 nach N8, wie D17: bis dahin zeigt die App „Keine Völkerdaten“), Stimme in Edge testen, Funk-Kopfhörer mit Weckton (T9), Spiel im randlosen Fenster (U9).

**Samstag, 05.12. – 1–2 echte Spiele**
15. Aufstellung eingeben, Prompt kopieren, Antwort einfügen, zuhören. Jede Antwort als Datei sichern und `.venv/Scripts/python tests/check_answer.py <datei>` laufen lassen.
16. Notieren: Dauer und Nutzen der einzelnen Kapitel und was mit → übersprungen oder per Klick wiederholt wurde (R1, U16); ob beim Zuhören der Plan fehlt (U18, N1); Minuten trotz Z3; Wiederholungen zwischen den Kapiteln; Stellen, die schlecht klingen, besonders Zahlen mit „mehr“ und „weniger“ (R3, N8); ob die Konter zum eigenen Volk passen (N4); ob die Start-Schritte und die Erinnerung im Spiel taugen (S4); ob der Kopfhörer rechtzeitig aufwacht (T9).
17. Für Maps ohne eingebaute Karte bei Bedarf eine eigene unter „Map-Karten“ → „2. Karte“ speichern.

**Danach**
18. Nach den echten Antworten entscheiden: Schalter „nach Map anhalten“ (R1), PLAN zurück und KERN vorlesen (U18, N1); Prompt und Parser nachschärfen; weitere Map-Karten (B3), zuerst Arena, sobald Inhaber die korrigierte Karte geprüft hat (N3).
19. Veröffentlichung vorbereiten (G13, T8), Entscheidung Vue (T1).

### P1
- **Eingebaute Map-Karten und deutsche Map-Namen** (M7, M8; zurückgestellt, bis Inhaber sie braucht): Skript für den Spielordner, Namen in die Auswahlliste, erste Karten für die 3–5 meistgespielten Maps (Vorschlag: Arena, Arabia, Black Forest, Gold Rush, Nomad), die übrigen später.
- **Konter-Einheiten** (§10), samt KONTER-CHECK im Prompt; schließt die Lücke aus N4.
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
- Bis dahin gilt der Zusatz zu Regel 5 aus N4 (nichts, was unter „Fehlt“ steht). Der KONTER-CHECK schließt auch die Lücke bei Einheiten, die 40 bis 60 % der Völker haben (§5.7).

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
