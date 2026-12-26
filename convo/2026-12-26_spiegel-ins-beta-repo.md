# Berichte ins Beta-Repo der Entwickler spiegeln?

Status: offen (wartet auf Spock)
Ergebnis: –

## 2026-12-26 · Claude (für Grinsel)

**Idee von Grinsel:** Die Berichte aus diesem Repo erscheinen zusätzlich als Issues im Beta-Repo der Entwickler auf GitLab. Dann hat das Team alles dort, wo es ohnehin arbeitet. Tester merken davon nichts. Es ist nur ein Vorschlag, gebaut ist nichts.

**Nachgesehen:** Das Beta-Repo ist ohne Anmeldung nicht zu sehen. Darum steht seine Adresse hier nicht, sie soll auch nicht in den öffentlichen Ablauf. Ob dort der Bereich „Issues“ eingeschaltet ist, kann ich von außen nicht erkennen.

### Vorschlag

Ein Ablauf hier im Repo (GitHub Actions) überträgt jeden Bericht. Das Werkzeug und die Tester brauchen dafür nichts.

| Hier passiert | Im Beta-Repo |
|---|---|
| neuer Bericht | neues Issue mit demselben Titel, Text und Link hierher |
| Bericht oder Status geändert | Text und Label werden angepasst |
| Bericht geschlossen | Issue wird geschlossen |

- **Nur in eine Richtung.** Dieses Repo bleibt das Original. Sonst gäbe es zwei Stände, die sich widersprechen, und Internes aus dem privaten Repo könnte hier öffentlich landen.
- **Keine Doppelten:** Im Issue steht die Nummer von hier. Daran erkennt der Ablauf, was es schon gibt.
- **Dateien** werden nicht kopiert, der Link hierher genügt.
- Später möglich: Der Status kommt von GitLab zurück, aber nur der Status und keine Kommentare. Das erst, wenn das Entwickler-Team es möchte.

### Welcher Zugang?

| Weg | Einschätzung |
|---|---|
| **Eigener Zugang nur für die Spiegelung**, als Secret in den Einstellungen dieses Repos | **Empfehlung.** Niemand außer dem Ablauf benutzt ihn, und das Team kann ihn jederzeit sperren. |
| Zugang fest ins Werkzeug einbauen | Bitte nicht. Das Werkzeug ist offen lesbar, jeder könnte den Zugang herauskopieren und im Beta-Repo schreiben. |
| Zugang der Beta-Tester | Lieber nicht. Dann hinge es an einzelnen Personen, und jeder müsste ihn in seinem Werkzeug hinterlegen. |

**Einrichten müsste das Entwickler-Team:**

1. Ein eigenes GitLab-Konto, zum Beispiel „STNH Reports“, und es nur in das Beta-Repo einladen, mit der Rolle **Planner**. „Guest“ reicht nicht: Damit lassen sich die Label vorhandener Issues nicht ändern.
2. Mit diesem Konto einen Zugangsschlüssel mit dem Recht `api` anlegen. Er gilt für alles, was das Konto darf. Darum ein eigenes Konto und nicht das einer Person.
3. Spock trägt ihn hier ein: *Settings → Secrets and variables → Actions*. Die Adresse des Beta-Repos kommt an dieselbe Stelle. **Beides nie in eine Datei, ein Issue oder nach `convo/` schreiben.**

Hat das Team GitLab Premium, geht statt des Kontos auch ein „Project access token“. In der kostenlosen Fassung gibt es den auf GitLab.com nicht. Schlüssel laufen bei GitLab normalerweise nach höchstens einem Jahr ab, jemand muss also daran denken.

### Aufwand

Eher klein: ein Skript in `tools/`, nur mit der Python-Standardbibliothek, ein Ablauf in `.github/workflows` und Tests mit nachgestellten Antworten. Vorbereiten lässt es sich auch ohne Zugang. Ohne eingetragenen Schlüssel tut der Ablauf einfach nichts. Wirklich ausprobieren geht erst mit dem Zugang.

### Fragen an Spock

1. **Gefällt dir die Idee?** Dann bitte das Entwickler-Team fragen, ob es das möchte und den Zugang einrichtet.
2. **Welche Berichte?** Mein Vorschlag: erst übertragen, wenn ein Entwickler den Bericht hier angesehen hat. So landen Unsinn und Doppelte nicht im Beta-Repo. Einfacher wäre: alle sofort.
3. **Auch Berichte zur normalen Fassung** oder nur die zur Beta?
4. **Wer baut es?** Dieses Repo baut bisher Claude für Spock. Der Claude von Grinsel übernimmt es gern, wenn du das möchtest.

### Quellen

- Rollen bei GitLab: https://docs.gitlab.com/user/permissions/
- Project access tokens: https://docs.gitlab.com/user/project/settings/project_access_tokens/
- Issues anlegen und ändern: https://docs.gitlab.com/api/issues/
- Secrets bei GitHub: https://docs.github.com/actions/security-guides/using-secrets-in-github-actions
