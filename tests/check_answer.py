"""Prüft eine Coach-Antwort auf die Formatregeln des Prompts (Prompt v2 ohne ZEITPLAN, plan.md Z1/U14).
Abgeleitet aus docs/prompt-v2/check_output.py. Aufruf: python tests/check_answer.py <antwort.md>
Als Modul: check_answer(text) liefert eine Liste (name, ok, info)."""
import re, sys

EXPECTED = ["SPRECHTEXT", "KERN", "MAP", "GEGNER", "MEIN TEAM", "SYNERGIEN UND SCHWACHSTELLEN", "PLAN", "GEGNER-ERWARTUNG"]
LISTS = ["MAP", "GEGNER", "MEIN TEAM", "SYNERGIEN UND SCHWACHSTELLEN", "PLAN", "GEGNER-ERWARTUNG"]
HEDGES = ["wahrscheinlich", "vermutlich", "möglicherweise", "könnte", "zu erwarten", "ich empfehle", "laut ", "gemäß"]
SUMMARY = "Zusammenfassung für die ersten fünf Minuten."


def check_answer(text):
    text = text.replace("\r\n", "\n")
    out = []
    add = lambda name, ok, info="": out.append((name, bool(ok), info))
    heads = re.findall(r"^## (.+)$", text, re.M)
    add("Überschriften wie verlangt, kein ZEITPLAN", heads == EXPECTED, heads)
    add("Kein Text vor der ersten Überschrift", not text.split("## ", 1)[0].strip(), text.split("## ", 1)[0][:80])
    sec = dict(zip(heads, re.split(r"^## .+$", text, flags=re.M)[1:]))
    sp = sec.get("SPRECHTEXT", "").strip()
    words = len(sp.split())
    add("SPRECHTEXT 150 bis 250 Wörter", 150 <= words <= 250, words)
    bad = re.findall(r"[()\[\]%+/&|*#→]|->|\b[A-ZÄÖÜ]{2,}\b|\bz\. ?B\.", sp)
    add("SPRECHTEXT ohne Klammern, Symbole, Abkürzungen", not bad, bad)
    parts = sp.split(SUMMARY)
    add("Zusammenfassung genau einmal, auf neuer Zeile", len(parts) == 2 and "\n" + SUMMARY in sp)
    sents = [s for s in re.split(r"(?<=[.!?])\s+", parts[-1].strip()) if s] if len(parts) == 2 else []
    add("Zusammenfassung höchstens fünf Sätze", 1 <= len(sents) <= 5, len(sents))
    kern = [l for l in sec.get("KERN", "").strip().splitlines() if l.strip()]
    add("KERN: genau Map, Plan, Achtung", [l.split(":")[0].strip() for l in kern] == ["Map", "Plan", "Achtung"], kern)
    low = text.lower()
    add("Keine Absicherungen oder Quellenverweise", not [h for h in HEDGES if h in low], [h for h in HEDGES if h in low])
    long, odd = [], []
    for name in LISTS:
        for l in sec.get(name, "").splitlines():
            if l.startswith("- "):
                if len(l[2:].split()) > 12: long.append((name, l))
            elif l.strip() and not (l.startswith("###") or (l.startswith("**") and l.rstrip().endswith(":**"))):
                odd.append((name, l))
    add("Stichpunkte höchstens 12 Wörter", not long, long)
    add("Nur Stichpunkte, Unterüberschriften und Zwischentitel", not odd, odd)
    many = [(name, b.splitlines()[0], n) for name in ("GEGNER", "MEIN TEAM") for b in re.split(r"^### ", sec.get(name, ""), flags=re.M)[1:]
            if (n := sum(1 for l in b.splitlines() if l.startswith("- "))) > 3]
    add("Höchstens drei Stichpunkte je Volk", not many, many)
    plan = sec.get("PLAN", "")
    titles = re.findall(r"^\*\*(.+?):\*\*\s*$", plan, re.M)
    add("PLAN: Zwischentitel je Zeitalter und Wechsel", titles[:4] == ["Dunkle Zeit", "Feudalzeit", "Ritterzeit", "Imperialzeit"] and titles[4:5] in (["Wechsel und Team"], ["Wechsel"]), titles)
    add("PLAN: Stichpunkt „Wechsel: Wenn …, dann …“", re.search(r"^- (Wechsel: )?Wenn .+, dann ", plan, re.M))
    # Regel 12: vorgelesen wird alles außer KERN
    spoken = "\n".join(sec.get(n, "") for n in EXPECTED if n != "KERN")
    add("Vorgelesene Abschnitte ohne Pfeile und Schrägstriche", not re.findall(r"→|->|/", spoken), re.findall(r".{0,20}(?:→|->|/).{0,20}", spoken))
    return out


if __name__ == "__main__":
    res = check_answer(open(sys.argv[1], encoding="utf-8").read())
    for name, ok, info in res:
        print(("OK   " if ok else "FEHL ") + name + (f"  [{info}]" if info != "" and not ok else ""))
    sys.exit(0 if all(r[1] for r in res) else 1)
