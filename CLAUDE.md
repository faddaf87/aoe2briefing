# aoe2briefing

Zuerst `plan.md` lesen: §1 Stand der Dinge, §3 geltende Entscheidungen, §4 Offen (nächster Spieleabend, offene Entscheidungen), §7 Technik, §8 Tests. Das Projekt ruht bis zum nächsten Spieleabend.

- `index.html` ist der Prototyp: eine Datei, Vanilla-JS, kein Build. Ob auf Vue umgestellt wird, entscheidet der Inhaber (plan.md T1).
- Oberfläche und Prompt derzeit auf Deutsch, Englisch kommt dazu (plan.md U10).
- Prompt und Antwort-Parser bilden einen Vertrag (plan.md §7.4) – nur gemeinsam ändern. Briefing-Prompt und Frage-Prompt teilen `promptFacts` und `RULE`.
- Mit API-Schlüssel ruft die App die Claude API direkt auf (plan.md T16).
- Niemals Live-Spieldaten lesen (Aufnahmen, Speicher, APIs mit mehr als dem Ladebildschirm) – Fair Play.
- Nach Änderungen: `.venv/Scripts/python tests/make_fixture.py tests/fix && .venv/Scripts/python tests/run_test.py . tests/fix tests/shots` (Einrichtung: plan.md §8)
- Mit echten Daten (einmal `tests/get_real.py tests/real`): `.venv/Scripts/python tests/real_test.py . tests/real tests/shots` (vergleicht mit den Golden-Files `tests/golden/prompt_v2_4v4.txt`, `prompt_2v2_arena.txt`, `prompt_frage_4v4.txt` und `vorzeichen_de.txt`; nach gewollten Änderungen an Prompt oder Völkertexten `--update-golden` anhängen und die Unterschiede durchsehen)
- Chat-Antwort prüfen: `.venv/Scripts/python tests/check_answer.py <datei>`, Antwort auf eine Frage zur Lage mit `--frage`
- `plan.md` pflegen wie in plan.md §10 beschrieben: Umgesetztes kurz in §1 und als Zeile in §3, Offenes in §4, Zurückgestelltes in §5, Verworfenes in §6, keine Verlaufsprosa.
- Keine Namen von Personen in Dateien und Commit-Nachrichten; der Projektinhaber heißt „Inhaber“. Vor einer Veröffentlichung `.venv/Scripts/python tests/check_public.py` (plan.md §4.4).
