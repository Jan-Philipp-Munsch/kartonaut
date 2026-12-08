# Hinweise für Claude

## Direkt auf `main` arbeiten

Seit 08.12.2026 keine Feature-Branches und keine Pull Requests mehr (Jan): Es ist ein Ein-Personen-Projekt,
die PRs haben sich nur gestaut.

- Direkt auf `main` committen und pushen, in kleinen, in sich fertigen Commits.
- Vor dem Push `git pull --rebase origin main`, weil mehrere Sessions parallel arbeiten können.
- Die CI läuft auch bei jedem Push auf `main` (native Firmware-Tests gibt es lokal nicht, kein g++).
  Nach Änderungen an Firmware, Platine oder Simulation den Lauf ansehen und einen roten Lauf sofort beheben.
- Keine neuen Branches oder Worktrees anlegen, außer Jan fragt ausdrücklich danach.

## README aktuell halten

`README.md` (Englisch) und `README.de.md` (Deutsch) sind die Startseite auf GitHub und sollen immer den
echten Projektstand zeigen. Jan möchte, dass sie mitgepflegt werden, ohne dass er danach fragt.

- Wer den Projektstand ändert (Commit auf `main`, Entscheidung, gebautes oder bestelltes Teil,
  neue Messwerte, geänderte Masse, neuer Versuch), zieht im selben Commit beide READMEs nach: „Auf einen
  Blick“, „Projektstand“ (Erledigt / Als Nächstes) und die betroffenen
  Abschnitte, dazu die Zeile `Stand:` / `Last updated:` mit dem Datum.
- Beide Fassungen inhaltlich gleich halten.
- Nur auf Dateien verlinken, die in `main` liegen.
- Zahlen (Masse, Schwerpunkt, Gipfelhöhe, Tests) aus der jeweils neuesten Quelle nehmen, nicht aus
  älteren Abschnitten abschreiben.
