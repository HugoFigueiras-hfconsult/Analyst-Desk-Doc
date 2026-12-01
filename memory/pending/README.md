# Wartendes Datenbündel aus Lauf 16

| Fakt | Wert |
|---|---|
| Erstellt | 2026-12-01, Lauf 16 (Kurz), geplante Aufgabe |
| Grund | Die Sitzung hat kein `publish_files`; veröffentlicht wurde über die Datenbank (Weg B) |
| Basis | Artefakt-Version 1795886390-97e3 (Dateistand der Daten weiter Lauf 5; Version unverändert seit Lauf 14) |
| Inhalt | `data/statements.json` (501), `moves.json` (258), `calls.json` (48), `calendar.json` (61), `kb.json` (76), `people.json` (169, unverändert seit Lauf 9), `stories.json`, `scenarios.json`, `desk.json`, `agent.json`, `prices.json` (76 Reihen aus dem Zweig `kurse`, weiter Abruf 30.11., 05:44 UTC: USA, DAX, Euro Stoxx 50, Stoxx 600, VIX und Futures Schluss 27.11., Bitcoin 28.11.; unverändert gegenüber Lauf 15, weil der Zweig am 1.12. zum Lauf nicht erneuert war) |
| Prüfung | `agent/check.py`: 0 Fehler, 0 Warnungen; Routentest lokal: 431 Routen mit dem Bündel, 431 mit altem Dateistand plus geplanter Datenbank und 431 mit altem Dateistand plus zurückgelesener Datenbank, je 0 Fehler; Seite und Bündel stimmen in allen Fällen überein (501 Aussagen, Ereignisse je Story, Positionen, Calls, Termine) |
| Schon im Desk | alles: 8 Überlagerungen `files/<name>` mit run 16 (rund 380 KiB; `prices` weiter mit run 15, `people` mit run 9) und 423 Dokumente in `stm` (davon 18 neue `r16-*`), 44 in `tl`; zurückgelesen und Dokument für Dokument mit dem Plan verglichen |
| Unterschied zur Datenbank | `r5-03`, `s33` und `s14` tragen im Bündel ihre alte `sw` (5, 1 und 1), in der Datenbank `sw: 9`, `sw: 10` und `sw: 11` (sonst übernimmt der Desk die Korrektur nicht). `w4-marks-0` fehlt im Bündel und steht in der Datenbank als `{del:1, sw:11}`. `r11-17`, `r13-05`, `r13-06` und `r6-02` tragen in beiden ihre ursprüngliche `sw` (11, 13, 13, 6). Aussagen aus `stm` führen dort zusätzlich `srcN`, `srcU` und `at` |
| Verwenden | Version noch gleich: alle elf Dateien als Dateien veröffentlichen; die Dokumente in `files`, `stm`, `tl` verfallen dann von selbst (`desk.sweep.n` = 16). Danach diesen Ordner entfernen |
