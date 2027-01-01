# Come segnalare un errore

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · Italiano · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · [Cymraeg](cy.md)

*Tradotto con l'IA, non controllato da un madrelingua.*

Ti serve solo un account GitHub gratuito.

1. Guarda prima la [panoramica](https://spock55000.github.io/stnh-reports/). Cerca l'ID dell'evento, la chiave o una parola del testo. Il tuo errore c'è già? Aprilo su GitHub e metti un 👍, oppure aggiungi un commento se sai qualcosa in più. In quel caso non scrivere una nuova segnalazione.
2. Apri [**Nuova segnalazione**](https://spock55000.github.io/stnh-reports/new.html) e scegli **Errore** o **Suggerimento**. Mentre scrivi, la pagina mostra segnalazioni simili. Alla fine apre GitHub con il tuo testo: lì aggiungi immagini e file e fai clic su **Create**. I piani di test e i moduli di GitHub si trovano [qui](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Compila il modulo, in inglese per favore. Sono obbligatori solo i campi con una stella rossa.
   - **Mod version:** la tua versione con la sua edizione: `release` (versione normale) o `beta`. Non è nell'elenco? Scegli **other (release)** o **other (beta)** e scrivila nel campo successivo.
   - **Tags:** gli stessi tag del forum su Discord, puoi sceglierne più di uno
   - **Summary:** una o due frasi
   - **Problem:** passaggi numerati, poi quello che succede
   - **Cause** (causa) e **Suggested fix** (soluzione proposta): solo se le conosci
   - **Screenshots:** fai clic nel campo e premi **Ctrl + V**
   - **Attachments:** apri [File per la tua segnalazione](https://spock55000.github.io/stnh-reports/files.html), scegli i tuoi file e trascina il nuovo `.zip` nel campo. La pagina toglie i nomi. Ci serve `error.log`, per problemi con gli eventi anche `game.log`, entrambi da `Documents/Paradox Interactive/Stellaris/logs`.
   - **Il gioco è andato in crash?** Allora ci serve la cartella più recente in `Documents/Paradox Interactive/Stellaris/crashes`, sempre con la stessa pagina. Non caricare mai `minidump.dmp`, può contenere il tuo account.
   - **Save game:** indica quali salvataggi hai. Puoi inviarne uno con la stessa pagina.
4. Fai clic su **Create**. Dopo un minuto o due la segnalazione è nella panoramica.

**Qui tutto è pubblico.** Niente nomi reali, niente percorsi con il tuo nome utente, salvataggi solo senza nomi di giocatori.

## Cosa significano i colori

| Colore | Stato | Significato |
|---|---|---|
| ● arancione scuro | Open | Nuovo, nessuno l'ha ancora guardato |
| ◉ giallo | Seen | Uno sviluppatore l'ha visto, non è ancora deciso nulla |
| ◉ giallo | Confirmed | L'errore esiste, non è ancora deciso nulla |
| ? blu scuro | Question | Il team ha una domanda, rispondi nei commenti |
| → azzurro | To be Fixed | Il team vuole correggerlo |
| → azzurro | Fixed in Dev | Corretto dagli sviluppatori, non ancora nella versione dei giocatori |
| → azzurro | Pending Beta Testing | Riprova nella beta e scrivi un commento |
| ◐ viola | Partly Fixed | L'errore è sparito in alcuni casi e c'è ancora in altri |
| ✓? verde chiaro | Tester Says Fixed | Un tester non vede più l'errore, il team non l'ha ancora chiuso |
| ✓ verde | Fixed | Risolto, con data e versione |
| ✗ bordeaux | Working as Intended | Non è un errore, è voluto così |
| ✗ bordeaux | User Error | Non è un errore della mod |
| ✗ bordeaux | Rejected | Non sarà cambiato |
| = grigio | Duplicate | Già segnalato, vedi la segnalazione collegata |

**Troppi colori?** Sopra l'elenco puoi passare da *Aspetto: colorato* a *Aspetto: sobrio*. Vale solo per te e in questo browser.

## Per i tester

**Da ricontrollare:** questo filtro della panoramica mostra le segnalazioni aperte di versioni precedenti. Se ne vedi una nella versione più recente, o non la vedi più, scrivi un commento.

**Hai provato una correzione?** Scrivi un commento che inizia con `works now` (ora funziona) o `still there` (c'è ancora), se vuoi con la versione. La panoramica li conta. Dopo una correzione, `works now` colora la segnalazione di verde chiaro. Entrambi in un solo commento, per esempio per due mappe, la colorano di viola. Resta aperta finché il team non la chiude.

**Piani di test:** gli sviluppatori elencano i punti da controllare. Rispondi con un commento, una riga per punto: `1.1 ok`, `1.1 bug cosa è successo` o `1.1 skip`. `Taking: 1.1` dice agli altri che stai provando un punto, `Giving back: 1.1` lo libera.

**L’IA è uno strumento, non una prova.** Un’IA ha trovato il bug? Guarda prima nel gioco. Se non puoi, scegli «Lo dice un’IA o uno strumento» sotto «Trovato tramite». La segnalazione riceve un segno e sta sotto le altre finché qualcuno non l’ha verificata.

**Usi lo strumento A.R.G.U.S.?** Può inviare la segnalazione da solo, [ecco come](https://spock55000.github.io/stnh-reports/argus.html).

GitHub ti avvisa per e-mail o con l'icona della campanella quando qualcuno risponde.
