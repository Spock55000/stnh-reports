# So meldest du einen Fehler

[English](../HOWTO.md) · Deutsch · [Français](fr.md) · [Español](es.md) · [Italiano](it.md) · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Mit KI übersetzt, nicht von einem Muttersprachler geprüft.*

Du brauchst nur ein kostenloses GitHub-Konto.

1. Sieh zuerst in der [Übersicht](https://spock55000.github.io/stnh-reports/) nach. Suche nach der Event-ID, dem Schlüssel oder einem Wort aus dem Text. Gibt es deinen Fehler schon? Dann öffne ihn auf GitHub und gib ein 👍, oder schreib einen Kommentar, wenn du mehr weißt. Bitte keinen neuen Bericht schreiben.
2. Öffne [**Neuer Bericht**](https://spock55000.github.io/stnh-reports/new.html) und wähle **Fehler** oder **Vorschlag**. Beim Tippen zeigt die Seite ähnliche Berichte. Am Ende öffnet sie GitHub mit deinem Text, dort hängst du Bilder und Dateien an und klickst auf **Create**. Testpläne und die Formulare von GitHub selbst sind [hier](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Füll das Formular aus, bitte auf Englisch. Nur Felder mit rotem Stern sind Pflicht.
   - **Mod version:** deine Version samt Fassung: `release` (normale Fassung) oder `beta`. Nicht in der Liste? Dann **other (release)** oder **other (beta)** wählen und ins nächste Feld schreiben.
   - **Tags:** dieselben wie im Discord-Forum, mehrere sind möglich
   - **Summary:** ein oder zwei Sätze
   - **Problem:** nummerierte Schritte, danach was passiert
   - **Cause** (Ursache) und **Suggested fix** (Lösungsvorschlag): nur wenn du sie kennst
   - **Screenshots:** ins Feld klicken und **Strg + V** drücken
   - **Attachments:** öffne [Dateien für deinen Bericht](https://spock55000.github.io/stnh-reports/files.html), wähle deine Dateien aus und zieh die neue `.zip` in das Feld. Die Seite nimmt Namen heraus. Wir brauchen `error.log`, bei Problemen mit Events auch `game.log`, beide aus `Documents/Paradox Interactive/Stellaris/logs`.
   - **Absturz?** Dann brauchen wir den neuesten Ordner in `Documents/Paradox Interactive/Stellaris/crashes`, auf derselben Seite. Lade nie `minidump.dmp` hoch, darin kann dein Konto stehen.
   - **Save game:** angeben, welche du hast. Schicken kannst du einen über dieselbe Seite.
4. Klick auf **Create**. Nach ein bis zwei Minuten steht der Bericht in der Übersicht.

**Alles hier ist öffentlich.** Keine echten Namen, keine Pfade mit deinem Benutzernamen, Spielstände nur ohne Spielernamen.

## Was die Farben bedeuten

| Farbe | Status | Bedeutung |
|---|---|---|
| ● dunkelorange | Open | Neu, noch niemand hat es angesehen |
| ◉ gelb | Seen | Ein Entwickler hat es gesehen, noch nichts entschieden |
| ◉ gelb | Confirmed | Den Fehler gibt es, noch nichts entschieden |
| ? dunkelblau | Question | Das Team hat eine Frage, bitte in den Kommentaren antworten |
| → hellblau | To be Fixed | Das Team will es beheben |
| → hellblau | Fixed in Dev | Von den Entwicklern behoben, noch nicht in der Version der Spieler |
| → hellblau | Pending Beta Testing | Bitte in der Beta nachtesten und kommentieren |
| ◐ violett | Partly Fixed | Der Fehler ist in manchen Fällen weg und in anderen noch da |
| ✓? hellgrün | Tester Says Fixed | Ein Tester sieht den Fehler nicht mehr, das Team hat ihn noch nicht abgeschlossen |
| ✓ grün | Fixed | Gelöst, mit Datum und Version |
| ✗ weinrot | Working as Intended | Kein Fehler, das ist so gewollt |
| ✗ weinrot | User Error | Kein Fehler der Mod |
| ✗ weinrot | Rejected | Wird nicht geändert |
| = grau | Duplicate | Schon gemeldet, siehe den verlinkten Bericht |

**Zu bunt?** Über der Liste kannst du von *Ansicht: bunt* auf *Ansicht: ruhig* umschalten. Das gilt nur für dich und nur in diesem Browser.

## Für Tester

**Bitte noch einmal prüfen:** Dieser Filter zeigt offene Berichte aus älteren Versionen. Siehst du einen davon in der neuesten Version oder nicht mehr, schreib einen Kommentar.

**Eine Behebung getestet?** Schreib einen Kommentar, der mit `works now` (geht jetzt) oder `still there` (noch da) beginnt, gern mit Version. Die Übersicht zählt mit. Nach einer Behebung färbt `works now` den Bericht hellgrün. Beides in einem Kommentar, etwa für zwei Karten, färbt ihn violett. Er bleibt offen, bis das Team ihn abschließt.

**Testpläne:** Die Entwickler nennen Punkte zum Prüfen. Antworte mit einem Kommentar, eine Zeile je Punkt: `1.1 ok`, `1.1 bug was passiert ist` (auf Englisch) oder `1.1 skip` (nicht prüfbar). Mit `Taking: 1.1` sagst du den anderen, dass du einen Punkt testest, mit `Giving back: 1.1` gibst du ihn zurück.

**KI ist ein Werkzeug, kein Beweis.** Hat eine KI den Fehler gefunden? Sieh bitte zuerst im Spiel nach. Geht das nicht, wähle bei „Gefunden durch“ die Antwort „Eine KI oder ein Werkzeug sagt das“. Der Bericht bekommt dann ein Zeichen und steht unter den anderen, bis ihn jemand geprüft hat.

**Du nutzt das Werkzeug A.R.G.U.S.?** Es kann den Bericht selbst schicken, [so geht es](https://spock55000.github.io/stnh-reports/argus.html).

Antwortet jemand, meldet sich GitHub per E-Mail oder an der Glocke.
