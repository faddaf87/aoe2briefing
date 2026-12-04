# AIofEmpires

Zuerst `plan.md` lesen – dort stehen Ziel, Entscheidungslog (§3), Ist-Stand (§5), Tests (§8) und Roadmap (§9).

- `index.html` ist der Prototyp: eine Datei, Vanilla-JS, kein Build. Ob auf Vue umgestellt wird, entscheidet Inhaber (plan.md §3.5, T1).
- Oberfläche und Prompt derzeit auf Deutsch, Englisch kommt dazu (plan.md §3.4, U10).
- Prompt und Antwort-Parser bilden einen Vertrag (plan.md §5.4) – nur gemeinsam ändern.
- Niemals Live-Spieldaten lesen (Aufnahmen, Speicher, APIs mit mehr als dem Ladebildschirm) – Fair Play.
- Nach Änderungen: `.venv/Scripts/python tests/make_fixture.py tests/fix && .venv/Scripts/python tests/run_test.py . tests/fix tests/shots` (Einrichtung: plan.md §8)
- Mit echten Daten (einmal `tests/get_real.py tests/real`): `.venv/Scripts/python tests/real_test.py . tests/real tests/shots` (vergleicht mit `tests/golden/prompt_v2_4v4.txt`; nach gewollten Prompt-Änderungen `--update-golden` anhängen)
- Chat-Antwort prüfen: `.venv/Scripts/python tests/check_answer.py <datei>`
- Neue Annahmen/Entscheidungen in plan.md §3 nachtragen.
