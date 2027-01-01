# Jak zgłosić błąd

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Italiano](it.md) · [Português (Brasil)](pt.md) · Polski · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Przetłumaczone przez AI, niesprawdzone przez rodzimego użytkownika języka.*

Potrzebujesz tylko darmowego konta na GitHubie.

1. Najpierw zajrzyj do [przeglądu](https://spock55000.github.io/stnh-reports/). Szukaj ID zdarzenia, klucza lub słowa z tekstu. Twój błąd już tam jest? Otwórz go na GitHubie i zostaw 👍 albo napisz komentarz, jeśli wiesz coś więcej. Prosimy nie tworzyć nowego zgłoszenia.
2. Otwórz [**Nowe zgłoszenie**](https://spock55000.github.io/stnh-reports/new.html) i wybierz **Błąd** lub **Propozycja**. Podczas pisania strona pokazuje podobne zgłoszenia. Na końcu otwiera GitHub z twoim tekstem, tam dodajesz obrazy i pliki i klikasz **Create**. Plany testów i formularze samego GitHuba są [tutaj](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Wypełnij formularz, prosimy po angielsku. Wymagane są tylko pola z czerwoną gwiazdką.
   - **Mod version:** twoja wersja wraz z wydaniem: `release` (zwykła wersja) lub `beta`. Nie ma jej na liście? Wybierz **other (release)** lub **other (beta)** i wpisz ją w następnym polu.
   - **Tags:** te same co na forum Discorda, można wybrać kilka
   - **Summary:** jedno lub dwa zdania
   - **Problem:** ponumerowane kroki, a potem co się dzieje
   - **Cause** (przyczyna) i **Suggested fix** (proponowana poprawka): tylko jeśli je znasz
   - **Screenshots:** kliknij pole i naciśnij **Ctrl + V**
   - **Attachments:** otwórz [Pliki do zgłoszenia](https://spock55000.github.io/stnh-reports/files.html), wybierz pliki i przeciągnij nowy `.zip` do pola. Strona usuwa nazwy. Potrzebujemy `error.log`, a przy problemach z wydarzeniami także `game.log`, oba z `Documents/Paradox Interactive/Stellaris/logs`.
   - **Awaria gry?** Wtedy potrzebujemy najnowszego folderu z `Documents/Paradox Interactive/Stellaris/crashes`, na tej samej stronie. Nigdy nie przesyłaj `minidump.dmp`, może zawierać twoje konto.
   - **Save game:** podaj, które masz. Możesz wysłać jeden przez tę samą stronę.
4. Kliknij **Create**. Po minucie lub dwóch zgłoszenie pojawi się w przeglądzie.

**Wszystko tutaj jest publiczne.** Żadnych prawdziwych nazwisk ani ścieżek z nazwą użytkownika, zapisy gry tylko bez nazw graczy.

## Co oznaczają kolory

| Kolor | Status | Znaczenie |
|---|---|---|
| ● ciemnopomarańczowy | Open | Nowe, nikt jeszcze tego nie oglądał |
| ◉ żółty | Seen | Deweloper to widział, nic jeszcze nie ustalono |
| ◉ żółty | Confirmed | Błąd istnieje, nic jeszcze nie ustalono |
| ? ciemnoniebieski | Question | Zespół ma pytanie, odpowiedz w komentarzach |
| → jasnoniebieski | To be Fixed | Zespół chce to naprawić |
| → jasnoniebieski | Fixed in Dev | Naprawione przez deweloperów, jeszcze nie w wersji graczy |
| → jasnoniebieski | Pending Beta Testing | Sprawdź ponownie w becie i skomentuj |
| ◐ fioletowy | Partly Fixed | Błąd zniknął w niektórych przypadkach, a w innych nadal występuje |
| ✓? jasnozielony | Tester Says Fixed | Tester nie widzi już błędu, zespół jeszcze go nie zamknął |
| ✓ zielony | Fixed | Rozwiązane, z datą i wersją |
| ✗ bordowy | Working as Intended | To nie błąd, tak ma być |
| ✗ bordowy | User Error | To nie błąd moda |
| ✗ bordowy | Rejected | Nie zostanie zmienione |
| = szary | Duplicate | Już zgłoszone, zobacz powiązane zgłoszenie |

**Za kolorowo?** Nad listą możesz zmienić *Wygląd: kolorowy* na *Wygląd: spokojny*. Dotyczy to tylko ciebie i tej przeglądarki.

## Dla testerów

**Sprawdź ponownie:** ten filtr pokazuje otwarte zgłoszenia ze starszych wersji. Jeśli któreś z nich występuje w najnowszej wersji albo już nie występuje, napisz komentarz.

**Poprawka sprawdzona?** Napisz komentarz zaczynający się od `works now` (już działa) lub `still there` (nadal jest), najlepiej z wersją. Przegląd je zlicza. Po poprawce `works now` zmienia kolor zgłoszenia na jasnozielony. Oba w jednym komentarzu, na przykład dla dwóch map, zmieniają kolor na fioletowy. Pozostaje ono otwarte, dopóki zespół go nie zamknie.

**Plany testów:** deweloperzy podają punkty do sprawdzenia. Odpowiedz komentarzem, jeden wiersz na punkt: `1.1 ok`, `1.1 bug co się stało` (po angielsku) lub `1.1 skip` (nie da się sprawdzić). `Taking: 1.1` mówi innym, że testujesz punkt, `Giving back: 1.1` go zwalnia.

**AI to narzędzie, nie dowód.** Błąd znalazła AI? Najpierw sprawdź w grze. Jeśli się nie da, wybierz „Tak mówi AI lub narzędzie” w polu „Jak znaleziono”. Zgłoszenie dostaje znak i jest pod innymi, dopóki ktoś go nie sprawdzi.

**Używasz narzędzia A.R.G.U.S.?** Może samo wysłać zgłoszenie, [oto jak](https://spock55000.github.io/stnh-reports/argus.html).

GitHub powiadomi cię e-mailem lub dzwonkiem, gdy ktoś odpowie.
