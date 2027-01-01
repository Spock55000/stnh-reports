# Kurzanleitung für Betreuer

## So hängt alles zusammen

- **Issues** sind die Berichte. Dort wird gemeldet, gefragt und der Status geändert.
- **Die Webseite** zeigt dieselben Berichte übersichtlich an. Sie baut sich nach jeder Änderung von selbst neu, das dauert ein bis zwei Minuten. Auf der Seite selbst ändert man nichts.
- **Fork** braucht man nur, um die Seite oder diese Anleitung zu ändern. Wie alles aufgebaut ist und welche Datei wofür da ist, steht in [AUFBAU.md](AUFBAU.md).

## Neuer Bericht

Wie jemand meldet, steht auf der Seite [How to report](https://spock55000.github.io/stnh-reports/howto.html). Sie entsteht aus [HOWTO.md](HOWTO.md) und den Dateien in `howto`. Diesen Link kannst du Testern schicken:
`https://spock55000.github.io/stnh-reports/howto.html`

## Ampel und Status

| Ampel | Status auf GitHub | Im Werkzeug |
|---|---|---|
| ● dunkelorange, neu | open | gemeldet |
| ◉ gelb, gesehen | seen | – |
| ◉ gelb, gesehen | confirmed | bestätigt |
| ? dunkelblau, Frage offen | question | – |
| → hellblau, in Bearbeitung | to be fixed | angenommen |
| → hellblau, in Bearbeitung | fixed in dev | in Entwicklung behoben |
| → hellblau, in Bearbeitung | pending beta testing | bitte nachtesten |
| ◐ violett, teilweise behoben | partly fixed | teilweise behoben |
| ✓? hellgrün, Tester sagt behoben | tester says fixed | Tester sagt: behoben |
| ✓ grün, gelöst | fixed | behoben |
| ✗ weinrot, zurückgewiesen | working as intended | so gewollt |
| ✗ weinrot, zurückgewiesen | user error | Bedienfehler |
| ✗ weinrot, zurückgewiesen | rejected | abgelehnt |
| = grau, doppelt | duplicate | – |

**Mit der Maus:** Bericht unter **Issues** öffnen, rechts bei **Labels** auf das Zahnrad, den neuen Status anklicken. Der alte verschwindet von selbst. Bei Grün, Rot und Grau wird der Bericht auch von selbst geschlossen.

**Versehentlich geschlossen?** Unten im Bericht auf **Reopen issue** klicken. Zum Kommentieren den grünen Knopf **Comment** nehmen, nicht „Close with comment“ daneben.

**Mit einem Kommentar** (Liste zum Kopieren für Mitarbeiter: https://spock55000.github.io/stnh-reports/developers.html#comments): je eine eigene Zeile, das geht nur mit Rechten im Repo.

```
Status: To be Fixed
Fixed in: 7e555e79
```

Aus einem Fehler einen Vorschlag machen: `Kind: Suggestion`. Zurück geht es mit `Kind: Bug`. Label und Titel ändern sich von selbst, der Status bleibt. Ein Vorschlag trägt nie das Tag „Bug“: Es fällt weg und kommt mit `Kind: Bug` zurück. Das gilt auch, wenn du `kind: suggestion` oder `tag: Bug` von Hand setzt, dann zählt das zuletzt gesetzte Label. Beides geht auch zusammen mit `Status:` in einem Kommentar. Bei Testplänen ändert die Zeile nichts.

Schwere eines Fehlers setzen: `Severity: High`, `Medium` oder `Low`, weg damit: `Severity: None`. Das geht auch über das Label. Es gilt immer nur eines, das zuletzt gesetzte. High: Absturz, kaputter Spielstand oder ein Reich kommt nicht weiter. Medium: etwas funktioniert nicht, das Spiel geht weiter. Low: nur Text oder Anzeige. Ohne Angabe ist die Schwere einfach nicht bekannt, das ist kein Fehler.

**Ungeprüfte KI-Berichte:** Sagt der Bericht selbst, dass eine KI oder ein Werkzeug das gefunden und niemand es geprüft hat, bekommt er das Label `ai: unchecked`. Ist nur die Ursache von einer KI, heißt es `ai: cause`. Das kommt von der Frage „Found by“ im Formular oder von A.R.G.U.S. Hast du es geprüft: `AI: checked` als Kommentar, oder das Label entfernen. Selbst setzen: `AI: unchecked`. Solche Berichte stehen bei „dringend“ unter den anderen, ausgeblendet wird nichts.

`Fixed in:` allein genügt für „gelöst“. Die Version oder der Push steht dann mit dem Datum auf der Seite.

**Von selbst:** Antwortet ein Entwickler auf einen neuen Bericht, wird er gelb. Das gilt nicht für den Besitzer des Repos und nicht für den, der den Bericht geschrieben hat.

## Sprachen

Die Seite gibt es in zehn Sprachen: Englisch, Deutsch, Französisch, Spanisch, Italienisch, Portugiesisch (Brasilien), Polnisch, Russisch, Finnisch und Walisisch. Sie richtet sich nach dem Browser, oben kann man umschalten. Status, Tags, Formular und Berichte bleiben Englisch, damit alle dasselbe lesen. Die Anleitungen für Tester liegen in `howto`, die Wörter der Seite in `lang`. **Alles ist mit KI übersetzt und nicht von Muttersprachlern geprüft.** Dazu kommen zwei Scherzsprachen: Wer in der Suche `Qapla'` tippt, bekommt Klingonisch, mit `Kaiidth` oder `LLAP` Vulkanisch. Danach stehen sie im Sprachmenü. Beide kennen nur einige Wörter, der Rest bleibt Englisch.

## Notizen

Notizen sind die Kommentare unter dem Bericht. Sie stehen auch auf der Seite. **Alles ist öffentlich.**

## Nachtesten

Tester schreiben in einen Kommentar `works now` oder `still there`, am Anfang einer Zeile, gern mit Version. Die Seite zählt mit und zeigt, wer es war. Es zählt nur, was nach der letzten Behebung geschrieben wurde, und je Tester das letzte Wort.

Wartet ein Bericht auf einen Test („fixed in dev“ oder „pending beta testing“), ändert die Antwort auch den Status:

- Nur `works now`: Der Bericht wird hellgrün, „tester says fixed“. Das kann jeder mit einem GitHub-Konto auslösen.
- Nur `still there`, wenn er schon hellgrün ist: zurück auf „pending beta testing“.
- Beide Antworten in einem Kommentar, etwa für zwei Karten: Der Bericht wird violett, „partly fixed“. Das gilt auch, wenn er schon hellgrün ist. Danach ändern weitere Antworten den Status nicht mehr, denn die Seite weiß nicht, ob alles getestet ist. Weiter geht es mit einer Zeile `Status:` vom Team, auch das Werkzeug schickt sie.

Der Bericht bleibt dabei immer offen. Abschließen kann ihn nur das Team, mit „fixed“. Eine Zeile `Status:` vom Team geht vor.

## Testpläne

**New report → Test plans and the forms of GitHub → Test plan**. Je Punkt eine Zeile, darunter eingerückt die Beschreibung:

```
- [ ] 1.1 Trade route
    Build two starbases and connect them.
    Expected: a route appears
    Wrong: no route
    Empire: Ferengi
```

Tester antworten mit einem Kommentar, eine Zeile je Punkt: `1.1 ok`, `1.1 bug no route` oder `1.1 skip`. Die Seite zeigt die Ergebnisse je Punkt. Auf der Seite des Plans gibt es auch eine Textdatei, die das Werkzeug unter **✅ Testplan → Aus Datei …** einliest.

**Testpool: Wer testet was?** Auch das sind Zeilen in einem Kommentar unter dem Plan:

| Zeile | Wer | Wirkung |
|---|---|---|
| `Taking: 1.1, 1.3` | alle | Auf der Seite steht, wer den Punkt testet und seit wann. Niemand wird ausgesperrt |
| `Giving back: 1.3` | alle, nur für sich selbst | Der Punkt ist wieder frei |
| `1.1 ok` | alle | Ergebnis. Dahinter dürfen Datum, `Mod 7e555e79` und die Nummer eines Berichts stehen, etwa `1.1 bug no route, Mod 7e555e79 #45` |
| `Close: 1.3` und `Reopen: 1.3` | nur Team | Der Punkt ist für alle erledigt oder wieder offen |

- Nach 14 Tagen ohne Kommentar gilt ein Punkt wieder als frei. Der Name bleibt sichtbar.
- Ein Ergebnis ändert nie den Status eines Berichts.
- **Benachrichtigungen:** GitHub meldet jeden neuen Kommentar allen, die dem Plan folgen. Wer eine Zeile in seinem alten Kommentar ergänzt, löst keine aus. Mit einem Datum in der Zeile stimmt dann auch der Tag: `1.1 ok 2026-12-30`.
- Bekommt ein Punkt im Plan einen ganz anderen Titel, schreibt das Repo einen Kommentar dazu, und ältere Ergebnisse gelten als „zu einer älteren Fassung“.

## Das macht das Repo von selbst

- Bleibt eine Frage oder ein „bitte nachtesten“ 14 Tage ohne Antwort, erinnert es einmal mit einem Kommentar.
- Beantwortet der Tester eine Frage, wechselt die Ampel von „Frage offen“ zurück auf „gesehen“.
- Nennt ein neuer Bericht dasselbe Event oder denselben Schlüssel wie ein älterer, schreibt es einen Kommentar mit dem Link dazu.
- Auf der Seite stehen verwandte Berichte, der Verlauf der Status und unter **Versions**, was in welcher Version gelöst wurde.
- **Text für Discord:** Unter **Versions** lässt sich zu jeder Version ausklappen, was gelöst wurde, als fertiger Text zum Kopieren.
- **Am dringendsten:** Die Rangliste zeigt nur offene Berichte. Punkte: Absturz 10, „still there“ je 5, 👍 je 3, Notizen je 1 (höchstens 5), Alter 1 je Woche (höchstens 8). Berichte in Bearbeitung stehen am Ende.
- Hat ein Bericht einen Screenshot, steht ein kleines Bild in der Übersicht.
- **Zahlen und Dank:** Unten auf jeder Seite. Berichte je Monat, häufige Tags und eine Liste aller, die gemeldet oder getestet haben. Heißt jemand auf Discord anders als auf GitHub, führt `people.json` beide Namen zusammen.
- **Für Entwickler:** Jeder Bericht lässt sich am Ende als eine `.md`-Datei herunterladen oder für eine KI kopieren. Unten auf jeder Seite führt „Für Entwickler“ zu einer kurzen Erklärung.
- **Versionsverlauf der Seite:** Unten auf jeder Seite steht die Version, ein Klick zeigt, was neu ist. Die Einträge stehen in `changes.json`, neueste zuerst, auf Englisch und Deutsch. Bei jeder sichtbaren Änderung kommt oben eine Zeile dazu.
- **Abonnieren:** `feed.xml` meldet neue und gelöste Berichte in jedem Feed-Leser.
- **Vorschau beim Teilen:** Jede Seite nennt Titel, Status, Kurzfassung, Bild und Farbe für die Vorschau in Discord und anderswo. Ohne eigenes Bild wird `assets/preview.jpg` gezeigt.
- **Neu für dich:** Der Browser merkt sich den letzten Besuch und markiert, was danach neu oder geändert ist. Beim ersten Besuch ist nichts markiert.
- **Formularseite:** Der Knopf „Neuer Bericht“ öffnet `new.html`. Die Seite schlägt Reiche, Karten und ähnliche Berichte vor und öffnet dann GitHub mit dem fertigen Text. Die Namen stehen in `names.json` und stammen aus der normalen Fassung vom Workshop.
- „Habe ich auch“: Ein 👍 unter dem Bericht auf GitHub genügt. Die Seite zählt mit und kann danach sortieren.
- „Ansicht: ruhig“ über der Liste zeigt die Berichte schlichter, mit Farbstreifen statt gefüllter Schilder und ohne Zusammenfassung und Bild. Jeder wählt für sich, der Browser merkt es sich, auch für die übrigen Seiten.
- Filter stehen in der Adresse der Seite. Man kann den Link also mit Filtern verschicken.

## Tags

Es sind dieselben wie im Werkzeug und im Forum. Der Tester wählt sie im Formular, daraus werden von selbst Labels. Ändern kann man sie rechts bei **Labels**. Die Liste aller Tags und Status steht in `labels.json`.

## Spielstände, Logs und Abstürze

Die Seite [Dateien für deinen Bericht](https://spock55000.github.io/stnh-reports/files.html) nimmt Namen heraus und packt alles in eine `.zip` für den Bericht. Das geschieht im Browser, es wird nichts verschickt. Die Grenze von GitHub liegt bei 25 MB.

- **Spielstände:** Die Spielernamen werden zu „Player 1“, „Player 2“ und so weiter. Zum Laden die `.zip` entpacken und die `.sav` in einen Ordner in `save games` legen.
- **Logs:** Ersetzt werden Benutzernamen in Pfaden, E-Mail-Adressen, Steam-Nummern und die Namen von Audiogeräten.
- **Abstürze:** Der neueste Ordner aus `Documents/Paradox Interactive/Stellaris/crashes`. `minidump.dmp` bleibt immer draußen: Das ist eine Kopie des Arbeitsspeichers, darin stehen Benutzername und Steam-Nummer.
- Selbst eingegebene Namen, zum Beispiel für das Reich, bleiben stehen. Dateien, die sie nicht kennt, lässt die Seite weg.

Hat ein neuer Bericht den Tag „Crash“, aber keinen Absturz-Ordner, bittet ein Kommentar von selbst darum. Erzwingen kann das Formular es nicht, dort kann kein Feld von einem Tag abhängen.

## Versionen im Formular

Fassung und Version sind eine Auswahl, zum Beispiel `287b59 (release)` oder `7e555e79 (beta)`. So können sie nicht mehr voneinander abweichen.

**Neuer Push oder neues Stellaris:** **Actions → Update version list → Run workflow**, die Version eintragen, Art wählen (beta, release oder game). Sie steht dann als neueste im Formular. Offene Berichte aus älteren Versionen bekommen auf der Seite das Schild „older version“ und stehen unter „Please check again“.

Ohne Handgriff geht es auch: Die Liste sieht nach jedem neuen Bericht und jede Nacht nach, ob es neue Versionen gibt. Eine Version aus einem Bericht des Teams gilt als neueste, die von anderen Testern kommt dahinter. Übernommen werden nur Versionen aus Berichten vom Team oder aus Berichten, die schon jemand angesehen hat. Von Hand geht es in `versions.json`, neue Einträge kommen nach vorn. Falsche gehören dort unter `never`.
Weil der Lauf dabei selbst ins Repo schreibt, in Fork vor dem Ändern immer erst **Pull**.

## Wer darf was?

- Melden und kommentieren darf jeder mit einem GitHub-Konto.
- Status und Tags ändern dürfen nur eingeladene Leute: **Settings → Collaborators → Add people**.

## Ältere Berichte aus Discord einspielen

**Actions → Import reports → Run workflow**. Die Zahl sagt, wie viele neue Berichte angelegt werden, `0` heißt alle. Doppelt wird nichts angelegt. Berichte, die auf GitHub noch „Open“ sind, bekommen dabei den Status aus `import/reports.json`. Ein Status, den schon jemand gesetzt hat, bleibt.

## Wenn die Seite nicht stimmt

**Actions → Build overview → Run workflow**. Stimmen Labels nicht, dort auf **Set labels** sehen. Bleibt der Lauf rot, darauf klicken und die Meldung ansehen.
