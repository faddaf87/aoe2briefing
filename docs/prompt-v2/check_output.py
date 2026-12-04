# Prüft eine Coach-Antwort auf die Formatregeln aus Prompt v2.
# Aufruf: python3 check_output.py "AoE2 Testlauf v2.md"
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
heads = re.findall(r"^## (.+)$", text, re.M)
expected = ["SPRECHTEXT","KERN","MAP","GEGNER","MEIN TEAM","SYNERGIEN UND SCHWACHSTELLEN","PLAN","GEGNER-ERWARTUNG","ZEITPLAN"]
print("Überschriften ok:", heads == expected, heads if heads != expected else "")
print("Text vor erster Überschrift:", repr(text.split("## SPRECHTEXT")[0].strip()))
sections = dict(zip(heads, re.split(r"^## .+$", text, flags=re.M)[1:]))
sp = sections["SPRECHTEXT"].strip()
words = len(sp.split())
print("SPRECHTEXT Wörter:", words, "(150-250)")
bad = re.findall(r"[()\[\]%+/&|*#]|\b[A-ZÄÖÜ]{2,}\b|\bz\. ?B\.", sp)
print("Verbotene Zeichen/Abkürzungen im SPRECHTEXT:", bad)
summ = sp.split("Zusammenfassung für die ersten fünf Minuten.")
print("Zusammenfassungssatz vorhanden:", len(summ) == 2, "| beginnt auf neuer Zeile:", "\nZusammenfassung für die ersten fünf Minuten." in sp)
s_sent = [s for s in re.split(r"(?<=[.!?])\s+", summ[1].strip()) if s]
print("Zusammenfassung Sätze:", len(s_sent), "(max 5)")
kern = [l for l in sections["KERN"].strip().splitlines() if l.strip()]
print("KERN Zeilen:", len(kern), [l.split(":")[0] for l in kern])
hedges = ["wahrscheinlich","vermutlich","möglicherweise","könnte","zu erwarten","ich empfehle","laut ","gemäß"]
low = text.lower()
print("Absicherungen:", [h for h in hedges if h in low])
long = []
for name in ["MAP","GEGNER","MEIN TEAM","SYNERGIEN UND SCHWACHSTELLEN","PLAN","GEGNER-ERWARTUNG"]:
    for l in sections[name].splitlines():
        if l.startswith("- "):
            n = len(l[2:].split())
            if n > 12: long.append((name, n, l))
        elif l.strip() and not (l.startswith("###") or (l.startswith("**") and l.rstrip().endswith(":**"))):
            print("Nicht-Stichpunkt-Zeile in", name, ":", l)
print("Stichpunkte > 12 Wörter:", long)
for name in ["GEGNER","MEIN TEAM"]:
    for block in re.split(r"^### ", sections[name], flags=re.M)[1:]:
        n = sum(1 for l in block.splitlines() if l.startswith("- "))
        if n > 3: print("Zu viele Stichpunkte:", name, block.splitlines()[0], n)
zp = [l for l in sections["ZEITPLAN"].strip().splitlines() if l.strip()]
fmt = all(re.fullmatch(r"\d\d:\d\d \| [^|]+", l) for l in zp)
times = [int(l[:2])*60+int(l[3:5]) for l in zp]
print("ZEITPLAN Zeilen:", len(zp), "(5-8) | Format ok:", fmt, "| Bereich ok:", min(times) >= 300 and max(times) <= 2400, "| sortiert:", times == sorted(times))
print("ZEITPLAN Hinweise mit mehr als einem Satz:", [l for l in zp if len(re.findall(r"[.!?]", l.split("|")[1])) > 1])
