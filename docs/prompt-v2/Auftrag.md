# Auftrag: AoE2-Briefing-Generator auf Prompt v2 umstellen

## Kontext

Die Web-App erzeugt aus Map, Modus, Position und Völkern einen Prompt, den ich in einen LLM-Chat kopiere. Die Antwort lese ich auf dem zweiten Monitor und höre sie als Audio, während ich spiele. Der Prompt wurde überprüft, und es gibt eine verbesserte Fassung.

Referenzdateien (liegen bei diesem Auftrag, bitte ins Repo legen, z. B. unter `docs/prompt-v2/`):

- `AoE2 Prompt v2.md`: Soll-Ausgabe des Generators für das Beispielspiel (4v4, African Clearing, Polen auf der Flanke). Der Generator soll genau diese Struktur erzeugen.
- `AoE2 Testlauf v2.md`: Antwort eines Modells auf Prompt v2. Sie zeigt das angestrebte Ergebnis und dient als Testfall für den Validator (Paket H).
- `check_output.py`: Prüfskript für die Formatregeln der Antwort (optional, Paket H).

## Leitplanken

- Kein Overengineering. Kleine, nachvollziehbare Änderungen, möglichst ohne neue Abhängigkeiten.
- Keine Live-Infos und kein Ingame-Overlay. Alles bleibt statisch.
- Nutze den vorhandenen Stack und die vorhandene Projektstruktur. Lies zuerst das Repo: Wo wird der Prompt zusammengesetzt? Wo werden die aoe2techtree-Daten geladen? Wie wird die Datenaktualität (Warnfarbe ab einer Woche) geprüft? Das bleibt unverändert.
- Bevor du größer umbaust, zeig mir einen kurzen Plan. Arbeite danach die Pakete in der Reihenfolge unten ab, mit je einem eigenen Commit.
- Antworte mir auf Deutsch.

## Was am bisherigen Prompt gut ist und bleiben soll

- Erst die Daten, dann Regeln und Ausgabeformat.
- Völkerdaten mit Ladedatum, dazu die Regel, dass Völkerfakten nur aus diesen Daten kommen.
- Die Darstellung als Abweichung vom Standard („Fehlt“ / „Seltenere“). Sie spart Platz und zeigt die wichtigen Dinge.
- Die Markierung „(ungeprüft)“ statt Absicherungen, inklusive der Begründung im Prompt.
- Feste Überschriften, kein Text vor der ersten Überschrift, ZEITPLAN im Format `MM:SS | Hinweis`.
- SPRECHTEXT zuerst, mit wiederholter Zusammenfassung des Starts am Ende.
- Regel 2 für Völker ohne geprüfte Daten bleibt als fester Text, auch wenn sie im Einzelfall nicht greift.

## Arbeitspakete (nach Priorität)

### A. Datenqualität der Völkerfakten

**A1 Namen normalisieren.** Die Namen in „Fehlt“ und „Seltenere“ stammen aus den kurzen Beschriftungen des Techtrees, mit Zeilenumbrüchen und Kürzungen. Sie landen sonst in der Sprachausgabe. Nimm die vollen Namen aus den Sprachdaten von aoe2techtree, nicht die Kurzbeschriftungen. Falls es die nicht gibt: weiche Trennzeichen und Umbrüche korrekt entfernen und Abkürzungen über eine kleine Tabelle auflösen. Beispiele (vorher → nachher):

- Goldberg bau → Goldbergbau; Steinberg bau → Steinbergbau
- Ketten panzer → Kettenpanzer; Platten panzer → Plattenpanzer
- Block druck → Blockdruck; Bau kran → Baukran; Schmelz ofen → Schmelzofen
- Brust-geschirr → Brustgeschirr; Kräuter-medizin → Kräutermedizin; Dreifelder-wirtschaft → Dreifelderwirtschaft
- Holzfäller-lager → Holzfällerlager; Bergarbeiter-lager → Bergarbeiterlager
- Belagerungs-onager → Belagerungsonager; Belagerungs-ingenieure → Belagerungsingenieure
- Raketen-karren → Raketenkarren; Daumen-ring → Daumenring; Langschwert-kämpfer → Langschwertkämpfer
- Zweihand-schwertkämpf. → Zweihandschwertkämpfer
- Berittener Armbrustsch. → Berittener Armbrustschütze; S. Berittener Armbrustsch. → Schwerer Berittener Armbrustschütze
- Kettenhemd f. Bogenschütz. → Kettenhemd für Bogenschützen; Schuppenpz. für Pferde → Schuppenpanzer für Pferde

Echte Bindestriche bleiben (Champi-Krieger, Elite-Steppenlanzenreiter, Zwei-Mann-Säge).

**A2 Ein Name pro Einheit.** Dieselbe Einheit taucht mit verschiedenen Namen auf. Lege pro Einheit-ID oder Tech-ID genau einen Anzeigenamen fest und verwende ihn überall:

- Flügel-husar / geflügelter Husar → Geflügelter Husar
- Steppenreiter / Steppenlanzenreiter → Steppenlanzenreiter (Elite entsprechend)
- Wehrkirche / Befestigte Kirche → Befestigte Kirche
- Chevalier / Kavalier → Kavalier

Die Bonustexte selbst (Boni, Teamboni) nur dann umschreiben, wenn die Zuordnung über die ID eindeutig ist. Beispiel: „Späherkavallerie“ im polnischen Teambonus bleibt, solange nicht sicher ist, dass die ganze Linie gemeint ist.

**A3 Ersetzte Gebäude kennzeichnen.** „Fehlt“ enthält Gebäude, die ein Volk durch ein eigenes ersetzt. Das Modell liest daraus sonst falsche Schwächen wie „Polen ohne Mühle“. Neue Zeile vor „Fehlt“: `Ersetzt (kein Nachteil): X → Y`, und den Eintrag aus „Fehlt“ entfernen. Bekannte Fälle:

- Polen: Mühle → Gutshof
- Kitan: Feld → Weide
- Armenier: Kloster → Befestigte Kirche; Holzfällerlager, Bergarbeiterlager → Maultierkarren
- Inka: Mühle, Holzfällerlager, Bergarbeiterlager → Siedlung

Prüfe, ob sich das aus den Techtree-Daten allgemein ableiten lässt, sonst reicht eine kleine, gepflegte Zuordnung. Prüfe dabei auch die übrigen Völker auf solche Fälle.

**A4 Nach Map-Typ filtern.** Auf Landkarten Seekriegs-Einheiten und -Techs aus „Fehlt“ und „Seltenere“ entfernen (z. B. Trockendock, Glühendes Geschoss, Karacke, Galeone, Brander, Sprengfloß, Schnelles Feuerschiff, Kanonenschiff, Elite-Kanonenschiff, Katapultgaleone, Dromone, Karweelbeplankung). Die Bonustexte selbst bleiben unverändert. Über den Völkerdaten steht dann ein Hinweis: „Seekriegs-Einträge sind entfernt, weil die Map keinen Seekrieg hat.“

**A5 Gebäude erklären.** Völkereigene Gebäude (Gutshof, Weide, Siedlung, Befestigte Kirche, Maultierkarren, Feitoria …) bekommen eine Zeile „Gebäude:“ mit einer kurzen Erklärung aus den deutschen Hilfetexten von aoe2techtree. Ohne Erklärung muss das Modell vage bleiben oder gegen Regel 1 verstoßen. Die Erklärungen in Prompt v2 sind für den Test von Hand geschrieben. Ersetze sie durch die Texte aus den Daten.

**A6 Zeitalter der Spezialtechnologien.** Im Prompt steht „Spezialtechnologien (erst Ritterzeit, dann Imperialzeit)“. Das ist aus der Reihenfolge abgeleitet. Nimm die Zeitalter aus den Techtree-Daten und schreib sie, wenn möglich, direkt an jede Technologie.

**A7 Fehlende Gebäude bündeln (optional).** Fehlt ein ganzes Gebäude, fasse die Folgeeinträge zusammen, z. B. Inka: „Stall und damit alle Kavallerie (…)“. Das spart Platz und hebt den wichtigen Punkt hervor.

**A8 Datenabgleich.** Für die Inka nennen die Daten 15/20/25/30 % Nahrungsrabatt auf Militäreinheiten, aoe2insights nennt 5/10/15/20 %. Prüfe, welche Quelle aktuell ist. Falls das öfter vorkommt: optional einen Hinweis in der Datenaktualisierung, wenn Quellen sich widersprechen. Kein großer Abgleich-Mechanismus.

### B. Map-Karten

Das ist der wichtigste Punkt aus Coach-Sicht. Ohne Map-Karte rät das Modell und liest zum Beispiel auf einer Nomad-Map einen normalen Start vor. Das ist genau der Teil, den ich während des Spiels höre.

**B1 Datenformat.** Eine Datei pro Map oder eine gemeinsame Datei, im Format, das zum Projekt passt. Felder:

- Name
- Typ (Land / Wasser / Hybrid)
- Nomad ja/nein
- ID der Start-Vorlage
- Fakten (4 bis 8 Zeilen)
- Bewährte Hinweise (3 bis 6 Zeilen)
- geprüft am, Quellen

**B2 Erste Karte: African Clearing.** Den Inhalt aus Prompt v2 übernehmen. Quellen zum Nachprüfen:

- https://liquipedia.net/ageofempires/African_Clearing
- https://ageofempires.fandom.com/wiki/Nomad_(map) (Nomad-Start: drei verstreute Dorfbewohner, kein Späher, +275 Holz, +100 Stein)
- https://note.com/orehaoreha1/n/n76e1ae51fc83?hl=en (Waldrand, Baumgruppen, Teiche mit Uferfischen, Gold und Stein)
- https://sitaux.com/african-clearing/ (Bauplatz am Teich nahe dem Randwald, Haus sofort, Späher-Rush)

**B3 Weitere Karten.** Danach die Maps der aktuellen Ranglisten-Rotation. Jede Angabe braucht eine Quelle. Was nicht sicher belegt ist, kommt nicht in die Karte. Lieber eine kurze, sichere Karte als eine lange. Zeig mir die Karten zur Durchsicht, bevor sie verwendet werden.

**B4 Rückfall ohne Karte.** Dann steht im Prompt nur der Map-Typ (Land/Wasser/Hybrid, Nomad ja/nein), und Regel 3 greift: Das Modell nennt nur den Map-Typ. Die Angabe „Map-Typ + Nomad“ ist der Mindeststand für jede Map in der Auswahl, auch ohne volle Karte.

**B5 Map-Typ steuert** den Seekriegs-Filter (A4) und die Start-Vorlage (C).

### C. Start-Vorlagen

Der Start in den ersten fünf Minuten hängt fast nur vom Map-Typ ab und muss stimmen. Deshalb kommt er aus einer geprüften Vorlage und nicht aus dem Gedächtnis des Modells.

**C1** Vorlagen als Daten, ausgewählt über die Map-Karte. Zunächst „Nomad“ (Text aus Prompt v2). Danach „Standard Land“ für Maps mit Start-Dorfzentrum: erstellen und mit Quelle belegen, zur Durchsicht vorlegen. Weitere Vorlagen (Wasser, Hybrid) erst später.

**C2** Der Prompt enthält die passende Vorlage im Abschnitt START-VORLAGE, und Regel 4 schreibt sie verbindlich vor.

**C3 (optional, wenn Sprachausgabe in der App schon existiert)** Die App liest die Start-Vorlage sofort beim Spielstart selbst vor. Ich muss dann nicht warten, bis das Modell geantwortet hat. Gerade auf Nomad zählt jede Sekunde.

### D. Prompt-Vorlage (Regeln und Format)

Ziel ist der Aufbau von `AoE2 Prompt v2.md`. Unterschiede zu v1:

1. „nach Wichtigkeit sortiert“ entfernt, weil es der festen Reihenfolge der Abschnitte widerspricht.
2. Neue Zeile „Mein Tempo (Spieluhr): Feudalzeit meist bei etwa X Minuten, Ritterzeit bei etwa Y Minuten.“ aus den Einstellungen (E).
3. Map-Zeile mit Typ und Nomad-Kennzeichen, z. B. „African Clearing (Land, Nomad-Start)“.
4. Neue Abschnitte MAP-KARTE und START-VORLAGE vor den VÖLKER-FAKTEN.
5. Regel 1: Gebäude ergänzt, dazu „‚Ersetzt‘ ist kein Nachteil.“
6. Neue Regel 3: Map-Fakten nur aus der MAP-KARTE, sonst nur der Map-Typ. Vorher mussten SPRECHTEXT und KERN etwas über die Map sagen, auch ohne Wissen. Das hat zum Raten gezwungen.
7. Neue Regel 4: Der Start folgt der START-VORLAGE.
8. Regel 6: „Teamboni wirken für alle Spieler des jeweiligen Teams.“ (Alternative, optional: die aktiven Teamboni pro Team vorab auflisten.)
9. Regel 7: genau ein Hauptplan plus ein Auslöser für einen Wechsel.
10. Neue Regel 8: Zeitangaben passend zu meinem Tempo, nicht zu Profi-Timings.
11. Regel 9: „Namen wie in den VÖLKER-FAKTEN“ bleibt. Das ist erst sinnvoll, wenn A1 und A2 umgesetzt sind. Vorher stand das im Widerspruch zu „ohne Abkürzungen“ im SPRECHTEXT.
12. Neue Regel 11: Auf „Update: …“ antwortet das Modell mit drei vorlesbaren Sätzen. Damit kann ich nach dem Erkunden (ca. Minute 8 bis 10) gesichtete Gegner nachreichen, ohne Live-Daten.
13. SPRECHTEXT: „150 bis 250 Wörter“ statt „60 bis 120 Sekunden“, weil Modelle Sprechdauer schlecht schätzen. Der Start besteht aus allen Schritten der START-VORLAGE.
14. PLAN: Zwischentitel pro Zeitalter, danach **Wechsel und Team:** mit „Wechsel: Wenn …, dann …“ und dem Teamplan.
15. ZEITPLAN: mindestens zwei Einträge sind Wirtschafts-Checks (Dorfbewohner, Häuser, Weiterentwicklungen). Bei Gelegenheitsspielern bringt das am meisten.

### E. Einstellungen

- Zwei Felder für mein typisches Tempo (Feudalzeit, Ritterzeit, in Spielminuten), dauerhaft gespeichert, mit sinnvollen Vorgabewerten. Sie fließen in die Tempo-Zeile des Prompts.
- Keine weiteren Einstellungen ohne Rücksprache.

### F. ZEITPLAN-Ansagen (nur falls die App sie schon ansagt oder geplant ist)

- Die Zeiten im ZEITPLAN sind Spielzeit. Bei normaler Geschwindigkeit läuft die Spieluhr etwa 1,7-mal so schnell wie die echte Zeit. Ein Timer in Echtzeit muss das umrechnen, sonst kommen die Ansagen viel zu spät.
- Einfache Synchronisation: Startknopf beim Spielbeginn, Pausenknopf, optional ein Feld „Spieluhr steht gerade auf MM:SS“ zum Nachjustieren.
- Wenn es noch keine Ansagen gibt: nicht bauen, nur als Hinweis an mich.

### G. Update nach dem Erkunden (optional, klein)

Regel 11 steckt schon im Prompt. Optional ein Knopf, der „Update: “ plus ausgewählte Gegner und Richtung („neben mir“, „gegenüber“) in die Zwischenablage kopiert. Nur wenn das in fünf Minuten erledigt ist.

### H. Antwort prüfen (optional)

Falls die App die Antwort des Modells wieder einliest, z. B. für die ZEITPLAN-Ansagen: `check_output.py` zeigt die Prüfungen (Überschriften, Wortzahl SPRECHTEXT, Zusammenfassung, KERN, Stichpunktlänge, ZEITPLAN-Format und Zeitbereich). Wenn die App kein Python nutzt, in die Sprache der App übertragen. `AoE2 Testlauf v2.md` muss alle Prüfungen bestehen.

## Akzeptanzkriterien

- Für das Beispielspiel erzeugt der Generator einen Prompt, der inhaltlich `AoE2 Prompt v2.md` entspricht. Erlaubte Abweichungen: Ladedatum, Tempo-Werte und Gebäude-Erklärungen aus den echten Hilfetexten. Am besten als Golden-File-Test.
- Im erzeugten Prompt gibt es keine kaputten Namen: kein Kleinbuchstabe direkt nach einem Bindestrich in einem Wortinneren (außer bei bekannten echten Namen), kein Leerzeichen innerhalb eines zusammengesetzten Worts, keine Kürzung mit Punkt („sch.“, „f.“, „pz.“).
- Auf Landkarten stehen keine Seekriegs-Einträge in „Fehlt“ und „Seltenere“.
- Ersetzte Gebäude stehen unter „Ersetzt“, nicht unter „Fehlt“.
- Eine Map ohne Karte erzeugt den Rückfall mit Map-Typ und ohne erfundene Map-Fakten.
- Die Prüfung der Datenaktualität und die Warnfarbe funktionieren wie vorher.
