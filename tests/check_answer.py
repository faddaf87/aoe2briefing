"""Prüft eine Coach-Antwort auf die Formatregeln des Prompts (Kapitel statt SPRECHTEXT und PLAN, plan.md U16, Z3, §5.4).
Abgeleitet aus docs/prompt-v2/check_output.py. Aufruf: python tests/check_answer.py <antwort.md>
Als Modul: check_answer(text) liefert eine Liste (name, ok, info)."""
import re, sys

TEAM = ["KERN", "MAP", "MEIN VOLK", "VERBÜNDETE", "UNSERE KOMBI", "GEGNER", "GEGNER-KOMBI", "GEGNER-ERWARTUNG"]
DUEL = ["KERN", "MAP", "MEIN VOLK", "GEGNER", "MATCHUP", "GEGNER-ERWARTUNG"]  # 1v1
HEDGES = ["wahrscheinlich", "vermutlich", "möglicherweise", "könnte", "zu erwarten", "ich empfehle", "laut ", "gemäß"]
MINUTES = r"\bMinuten?\b|\bMin\.|\b\d{1,2}:\d{2}\b"
ABBR = r"\b[A-ZÄÖÜ]{2,}\b|\bz\. ?B\.|\bca\.|\bbzw\.|\bgg\.|\bu\. ?a\."


def bullets(block):
    return [l[2:].strip() for l in block.splitlines() if l.startswith("- ")]


def check_answer(text):
    text = text.replace("\r\n", "\n")
    out = []
    add = lambda name, ok, info="": out.append((name, bool(ok), info))
    heads = re.findall(r"^## (.+)$", text, re.M)
    add("Überschriften wie verlangt (Teamspiel oder 1v1)", heads in (TEAM, DUEL), heads)
    add("Kein Text vor der ersten Überschrift", not text.split("## ", 1)[0].strip(), text.split("## ", 1)[0][:80])
    sec = dict(zip(heads, re.split(r"^## .+$", text, flags=re.M)[1:]))
    kern = [l for l in sec.get("KERN", "").strip().splitlines() if l.strip()]
    add("KERN: genau Map, Plan, Achtung", [l.split(":")[0].strip() for l in kern] == ["Map", "Plan", "Achtung"], kern)
    low = text.lower()
    add("Keine Absicherungen oder Quellenverweise", not [h for h in HEDGES if h in low], [h for h in HEDGES if h in low])
    add("Keine Minuten- oder Uhrzeitangaben (Z3)", not re.findall(MINUTES, text), re.findall(r".{0,20}(?:" + MINUTES + r").{0,20}", text))
    long, odd = [], []
    for name in heads:
        if name == "KERN": continue
        for l in sec[name].splitlines():
            if l.startswith("- "):
                if len(l[2:].split()) > 12: long.append((name, l))
            elif l.strip() and not (l.startswith("###") or (l.startswith("**") and l.rstrip().endswith(":**"))):
                odd.append((name, l))
    add("Stichpunkte höchstens 12 Wörter", not long, long)
    add("Nur Stichpunkte, Unterüberschriften und Zwischentitel", not odd, odd)
    many = [(name, b.splitlines()[0], n) for name in ("GEGNER", "VERBÜNDETE") for b in re.split(r"^### ", sec.get(name, ""), flags=re.M)[1:]
            if (n := sum(1 for l in b.splitlines() if l.startswith("- "))) > 3]
    add("Höchstens drei Stichpunkte je Volk", not many, many)
    mine = sec.get("MEIN VOLK", "")
    add("MEIN VOLK: 3 bis 5 Stichpunkte, keine Unterüberschrift", 3 <= len(bullets(mine)) <= 5 and "###" not in mine, len(bullets(mine)))
    # MAP: Fakten und Folgerungen, dann **Start:** mit der Erinnerung als letztem Stichpunkt
    mp = sec.get("MAP", "")
    head, _, start = mp.partition("\n**Start:**")
    add("MAP: höchstens 4 Stichpunkte vor **Start:**", start and 1 <= len(bullets(head)) <= 4, len(bullets(head)))
    last = (bullets(start) or [""])[-1]
    add("MAP: letzter Stichpunkt erinnert an das Dorfzentrum", "Dorfzentrum" in last, last)
    exp = bullets(sec.get("GEGNER-ERWARTUNG", ""))
    add("GEGNER-ERWARTUNG: 3 bis 5 Stichpunkte, der letzte „Wenn …, dann …“", 3 <= len(exp) <= 5 and re.match(r"Wenn .+, dann ", exp[-1]), exp[-1:] or exp)
    # Regel 12: vorgelesen wird alles außer KERN
    spoken = "\n".join(sec[n] for n in heads if n != "KERN")
    add("Vorgelesene Abschnitte ohne Pfeile und Schrägstriche", not re.findall(r"→|->|/", spoken), re.findall(r".{0,20}(?:→|->|/).{0,20}", spoken))
    add("Vorgelesene Abschnitte ohne Abkürzungen", not re.findall(ABBR, spoken), re.findall(ABBR, spoken))
    return out


if __name__ == "__main__":
    res = check_answer(open(sys.argv[1], encoding="utf-8").read())
    for name, ok, info in res:
        print(("OK   " if ok else "FEHL ") + name + (f"  [{info}]" if info != "" and not ok else ""))
    sys.exit(0 if all(r[1] for r in res) else 1)
