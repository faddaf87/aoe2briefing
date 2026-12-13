# aoe2briefing

Ein Briefing zum Start einer Partie *Age of Empires II: Definitive Edition*, vorgelesen auf dem zweiten Monitor: was die Map bietet, was die Völker beider Teams können, und ein Plan. Während des Spiels beantwortet die App Fragen zur Lage („Gegner baut viele Ritter“).

*A pre-game briefing and in-game advisor for AoE2: DE, read aloud on a second monitor. German only for now.*

**Status:** Prototyp in Arbeit. Stand, Entscheidungen und offene Punkte stehen in [plan.md](plan.md).

## So funktioniert es
- Die Fakten zu den Völkern kommen aus den Spieldaten ([aoe2techtree](https://github.com/SiegeEngineers/aoe2techtree)). Claude fasst sie zusammen und leitet daraus den Plan ab.
- Mit eigenem Claude-API-Schlüssel kommt das Briefing direkt. Ohne Schlüssel kopiert die App den Prompt für einen beliebigen Chat.
- Fair Play: Die App liest keine Live-Daten aus dem Spiel. Die Aufstellung gibt man von Hand ein, die Lage beschreibt man selbst.

## Starten
1. Im Projektordner `python -m http.server 8000`, dann `http://localhost:8000` in Microsoft Edge öffnen (wegen der natürlichen deutschen Stimmen).
2. Oben auf „Keine Völkerdaten“ klicken, dann „Jetzt aktualisieren“.
3. Optional unter „Einstellungen“ einen Claude-API-Schlüssel eintragen. Er liegt unverschlüsselt im Speicher des Browsers.

Eine Datei (`index.html`), Vanilla-JS, kein Build. Tests: [plan.md §8](plan.md#8-tests).

## Lizenz und Hinweise
Code und eigene Texte stehen unter der [MIT-Lizenz](LICENSE). Die Völkerdaten kommen zur Laufzeit von aoe2techtree (MIT). Die Völkertexte in `tests/golden/` und `docs/prompt-v2/` stammen aus dem Spiel und gehören Microsoft; für sie gilt die MIT-Lizenz nicht.

aoe2briefing was created under Microsoft's "[Game Content Usage Rules](https://www.xbox.com/en-US/developers/rules)" using assets from Age of Empires II: Definitive Edition, and it is not endorsed by or affiliated with Microsoft.
