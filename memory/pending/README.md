# Wartendes Datenbündel aus Lauf 14

| Fakt | Wert |
|---|---|
| Erstellt | 2026-11-29, Lauf 14 (Kurz), geplante Aufgabe |
| Grund | Die Sitzung hat kein `publish_files`; veröffentlicht wurde über die Datenbank (Weg B) |
| Basis | Artefakt-Version 1795886390-97e3 (Dateistand der Daten weiter Lauf 5; die Version hat sich seit Lauf 13 geändert, weil die Seite neu veröffentlicht wurde: Commit »Money Rotation«) |
| Inhalt | `data/statements.json` (468), `moves.json` (238), `calls.json` (45), `calendar.json` (55), `kb.json` (75), `people.json` (169, unverändert seit Lauf 9), `stories.json`, `scenarios.json`, `desk.json`, `agent.json`, `prices.json` (76 Reihen aus dem Zweig `kurse`, Abruf 29.11., 05:29 UTC: USA, DAX, Euro Stoxx 50, Stoxx 600, VIX, Futures und Bitcoin Schluss 27.11.; unverändert übernommen. Die Balken vom 27.11. bei Gold-Future, Brent und Kupfer zeigen den Folgekontrakt und weichen vom Bündel aus Lauf 13 ab) |
| Prüfung | `agent/check.py`: 0 Fehler, 0 Warnungen; Routentest lokal: 421 Routen mit dem Bündel, 421 mit altem Dateistand plus geplanter Datenbank und 421 mit altem Dateistand plus zurückgelesener Datenbank, je 0 Fehler; Seite und Bündel stimmen in allen Fällen überein (468 Aussagen, Ereignisse je Story, Positionen, Calls, Termine) |
| Schon im Desk | alles: 9 Überlagerungen `files/<name>` mit run 14 (rund 406 KiB; `people` weiter mit run 9) und 390 Dokumente in `stm` (davon 17 neue `r14-*`), 44 in `tl`; zurückgelesen und Dokument für Dokument mit dem Plan verglichen. `files/agent` wurde nach einer Berichtigung des Laufprotokolls ein zweites Mal geschrieben (Version 8) |
| Unterschied zur Datenbank | `r5-03`, `s33` und `s14` tragen im Bündel ihre alte `sw` (5, 1 und 1), in der Datenbank `sw: 9`, `sw: 10` und `sw: 11` (sonst übernimmt der Desk die Korrektur nicht). `w4-marks-0` fehlt im Bündel und steht in der Datenbank als `{del:1, sw:11}`. `r11-17`, `r13-05` und `r13-06` tragen in beiden ihre ursprüngliche `sw` (11, 13, 13); die beiden letzten wurden in Lauf 14 mit `if_version` überschrieben. Aussagen aus `stm` führen dort zusätzlich `srcN`, `srcU` und `at` |
| Verwenden | Version noch gleich: alle elf Dateien als Dateien veröffentlichen; die Dokumente in `files`, `stm`, `tl` verfallen dann von selbst (`desk.sweep.n` = 14). Danach diesen Ordner entfernen |
