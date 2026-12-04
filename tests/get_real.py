"""Lädt echte Daten von aoe2techtree in einem festen Stand (für tests/real_test.py).
Aufruf: python tests/get_real.py tests/real [commit]   – ohne commit der feste Stand unten."""
import os, sys, urllib.request

PIN = "e56728e76b7d08301fba7b18d5f16bc8554c109a"  # „Implement DE Update 188329“, 27.10.2026
out = sys.argv[1]
ref = sys.argv[2] if len(sys.argv) > 2 else PIN
base = f"https://raw.githubusercontent.com/SiegeEngineers/aoe2techtree/{ref}/data/"
for rel in ("data.json", "locales/de/strings.json", "locales/en/strings.json"):
    p = os.path.join(out, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with urllib.request.urlopen(base + rel, timeout=60) as r, open(p, "wb") as f:
        f.write(r.read())
    print("ok", rel, os.path.getsize(p))
