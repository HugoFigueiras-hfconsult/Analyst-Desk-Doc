# Wartendes Datenbündel aus Lauf 17

| Fakt | Wert |
|---|---|
| Erstellt | 2026-12-02, Lauf 17 (Kurz), geplante Aufgabe |
| Grund | Die Sitzung hat kein `publish_files`; veröffentlicht wurde über die Datenbank (Weg B) |
| Basis | Artefakt-Version 1795886390-97e3 (Dateistand der Daten weiter Lauf 5; Version unverändert seit Lauf 14) |
| Inhalt | `data/statements.json` (514), `moves.json` (261), `calls.json` (49), `calendar.json` (63), `kb.json` (76), `people.json` (169, unverändert seit Lauf 9), `stories.json`, `scenarios.json`, `desk.json`, `agent.json`, `prices.json` (76 Reihen aus dem Zweig `kurse`, Abruf 1.12., 06:45 UTC: USA, DAX, Euro Stoxx 50, Stoxx 600, VIX und Futures Schluss 30.11., Bitcoin 29.11.; Gold-Future am 30.11. mit dem Februar-Kontrakt, Brent mit dem ausgelaufenen Januar-Kontrakt) |
| Prüfung | `agent/check.py`: 0 Fehler, 0 Warnungen; Routentest lokal: 433 Routen mit dem Bündel, 433 mit altem Dateistand plus geplanter Datenbank und 433 mit altem Dateistand plus zurückgelesener Datenbank, je 0 Fehler; Seite und Bündel stimmen in allen Fällen überein (514 Aussagen, Ereignisse je Story, Positionen, Calls, Termine) |
| Schon im Desk | alles: 9 Überlagerungen `files/<name>` mit run 17 (rund 490 KiB; `people` weiter mit run 9) und 436 Dokumente in `stm` (davon 13 neue `r17-*`), 44 in `tl`; zurückgelesen und Dokument für Dokument mit dem Plan verglichen |
| Unterschied zur Datenbank | `r5-03`, `s33` und `s14` tragen im Bündel ihre alte `sw` (5, 1 und 1), in der Datenbank `sw: 9`, `sw: 10` und `sw: 11` (sonst übernimmt der Desk die Korrektur nicht). `w4-marks-0` fehlt im Bündel und steht in der Datenbank als `{del:1, sw:11}`. `r11-17`, `r13-05`, `r13-06`, `r6-02` und `r16-08` (in Lauf 17 am Primärtext berichtigt) tragen in beiden ihre ursprüngliche `sw` (11, 13, 13, 6, 16). Aussagen aus `stm` führen dort zusätzlich `srcN`, `srcU` und `at` |
| Verwenden | Version noch gleich: alle elf Dateien als Dateien veröffentlichen; die Dokumente in `files`, `stm`, `tl` verfallen dann von selbst (`desk.sweep.n` = 17). Danach diesen Ordner entfernen |
