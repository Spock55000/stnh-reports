# So ist dieses Repo aufgebaut

Für alle, die hier etwas ändern oder einfach verstehen wollen, wie es geht. Programmierkenntnisse schaden nicht, zum Lesen braucht es keine. Die Bedienung steht in der [Kurzanleitung](ANLEITUNG.md).

## Die Idee in fünf Sätzen

1. Ein Bericht ist ein **Issue** bei GitHub. Dort liegt alles, eine eigene Datenbank gibt es nicht.
2. Passiert etwas an einem Issue, startet GitHub von selbst ein kleines Programm. Das heißt **Action**.
3. Das erste Programm (`tools/triage.py`) liest den Kommentar oder das Label und bringt die Labels in Ordnung.
4. Das zweite (`tools/build.py`) liest alle Issues und schreibt daraus fertige HTML-Seiten.
5. **GitHub Pages** zeigt diese Seiten. Es läuft also kein eigener Server, und es kostet nichts.

```
Melder schreibt ein Issue oder einen Kommentar
        │
        ▼
triage.yml ──► tools/triage.py      setzt Labels, zum Beispiel „status: confirmed“
        │
        ▼
pages.yml ───► tools/build.py       schreibt die Seiten, index.json und feed.xml
        │
        ▼
GitHub Pages zeigt die Webseite     A.R.G.U.S. liest index.json
```

## Was liegt wo?

| Ort | Wofür |
|---|---|
| `tools/` | die Programme, siehe unten |
| `.github/workflows/` | wann welches Programm startet |
| `.github/ISSUE_TEMPLATE/` | die Formulare, die man bei GitHub ausfüllt |
| `labels.json` | alle Labels mit Farbe und Bedeutung: Status, Tags, Schwere |
| `lang/` | die Texte der Webseite in den anderen Sprachen und die Flaggen |
| `HOWTO.md`, `howto/` | „So meldest du einen Fehler“, je Sprache eine Datei |
| `changes.json` | die Liste „Was ist neu“ |
| `versions.json` | Versionen von Mod und Spiel für das Formular |
| `people.json`, `names.json` | wie jemand angezeigt wird und wer hinter welchem Namen steht |
| `settings.json` | Schalter, zum Beispiel ob A.R.G.U.S. den Weg über Discord anbietet |
| `import/` | ältere Berichte aus Discord |
| `assets/` | Bilder für die Webseite |
| `tests/` | prüfen, ob nach einer Änderung noch alles geht |

## Die Programme in `tools/`

Sie brauchen nur Python, keine weiteren Pakete. Oben in jeder Datei steht ein Satz, wofür sie da ist.

| Datei | Wofür |
|---|---|
| `build.py` | baut alle Seiten. Ruft die meisten anderen auf |
| `triage.py` | macht aus Kommentaren wie `Status: Fixed` das richtige Label. Prüft auch, ob die Person das darf |
| `form.py`, `new.js` | die Seite „Neuer Bericht“ |
| `plan.py`, `plan.js`, `plans.py` | Testpläne: die Seite zum Anlegen und das Auswerten der Ergebnisse |
| `dev.py` | die Seite „Für Entwickler“ und jeder Bericht als Textdatei |
| `howto.py` | macht aus `HOWTO.md` eine Seite |
| `argus.py` | die Seite über A.R.G.U.S. |
| `stats.py` | Zahlen und Dank, dazu der Feed |
| `files.js` | nimmt Namen aus Spielständen und Logs. Das passiert nur im Browser |
| `versions.py` | hält die Liste der Versionen aktuell |
| `remind.py` | erinnert einmal, wenn zwei Wochen niemand antwortet |
| `import_reports.py` | legt ältere Berichte aus Discord an |

## Die Sprachen

Auf der Seite steht alles zuerst auf Englisch. Im Programm ist ein übersetzbarer Text mit `T("…")` umschlossen. Der Browser sucht denselben englischen Satz in `lang/de.json` und setzt den deutschen ein. **Änderst du einen englischen Satz, musst du ihn auch in allen Dateien in `lang/` ändern**, sonst bleibt er dort englisch. Ein Test merkt das.

## Etwas ändern und ausprobieren

1. Datei ändern.
2. Im Ordner des Repos eine Eingabeaufforderung öffnen und die Tests starten: `python -m unittest discover -s tests`. Am Ende muss `OK` stehen.
3. Die Seite mit erfundenen Berichten bauen: `python tools/build.py --sample tests/sample.json`. Danach die `index.html` im Ordner `site` doppelt anklicken.
4. Mit Fork hochladen. Nach ein bis zwei Minuten ist es online.

## Gute Stellen zum Üben

- **Ein Satz:** einen Text in `tools/argus.py` und in `lang/de.json` ändern.
- **Eine Farbe:** in `labels.json` oder oben in `tools/build.py` bei `CSS`.
- **Wie ein Befehl erkannt wird:** in `tools/triage.py` die Zeile mit `COMMAND` und danach die Funktion `commands`.
