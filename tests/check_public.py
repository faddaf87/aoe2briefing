"""Prüft vor einer Veröffentlichung, dass keine privaten Wörter (z. B. Namen) im Projekt stehen (plan.md §4.4).

Die Wörter stehen außerhalb des Projekts in ~/.aoe2briefing-private (Windows: %USERPROFILE%\\.aoe2briefing-private),
eine Zeile je Wort, Zeilen mit # werden übersprungen; ersatzweise in der Umgebungsvariablen AOE_PRIVATE_WORDS (mit Komma getrennt).
Gesucht wird ohne Rücksicht auf Groß- und Kleinschreibung in allen Dateien, die veröffentlicht würden (im Git und nicht ignoriert),
in ihren Pfaden und in der Git-Historie (Autoren, Commit-Nachrichten, alle früheren Dateistände).
Die Ausgabe zeigt die Wörter nur abgekürzt, damit sie nicht in einem Protokoll landen.

Aufruf: python tests/check_public.py [--ohne-historie]
  --ohne-historie  die Git-Historie nicht prüfen, z. B. wenn ein neues Repository nur aus dem aktuellen Stand entsteht
Rückgabe: 0 = sauber, 1 = Treffer, 2 = keine Wortliste."""
import os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIST = Path.home() / ".aoe2briefing-private"


def words():
    w = []
    if LIST.exists():
        w += [l.strip() for l in LIST.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    w += [x.strip() for x in os.environ.get("AOE_PRIVATE_WORDS", "").split(",") if x.strip()]
    return sorted({x.lower() for x in w})


def mask(w):
    return w[0] + "…" + f"({len(w)})"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def main():
    ws = words()
    if not ws:
        print(f"Keine Wortliste: {LIST} anlegen (eine Zeile je Wort) oder AOE_PRIVATE_WORDS setzen.")
        return 2
    hits = []
    # Dateien, die veröffentlicht würden: im Git oder neu, aber nicht ignoriert
    for rel in git("ls-files", "-co", "--exclude-standard", "-z").decode("utf-8").split("\0"):
        if not rel:
            continue
        p = ROOT / rel
        low = rel.lower()
        hits += [(f"Pfad {rel}", w) for w in ws if w in low]
        try:
            data = p.read_bytes().lower()
        except OSError:
            continue
        for w in ws:
            n = data.count(w.encode("utf-8"))
            if n:
                hits.append((f"{rel} ({n}×)", w))
    if "--ohne-historie" not in sys.argv:
        for c in git("rev-list", "--all").decode().split():
            meta = git("show", "-s", "--format=%an%n%ae%n%cn%n%ce%n%B", c).decode("utf-8", "replace").lower()
            body = git("show", "--format=", "-p", "--no-color", c).decode("utf-8", "replace").lower()
            hits += [(f"Commit {c[:7]}: Autor oder Nachricht", w) for w in ws if w in meta]
            hits += [(f"Commit {c[:7]}: Dateiinhalt", w) for w in ws if w in body]
    for where, w in hits:
        print(f"TREFFER {mask(w)}  {where}")
    print("Sauber." if not hits else f"{len(hits)} Treffer. Vor dem Veröffentlichen entfernen (plan.md §4.4).")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
