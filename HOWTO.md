# How to report a bug

English · [Deutsch](howto/de.md) · [Français](howto/fr.md) · [Español](howto/es.md) · [Italiano](howto/it.md) · [Português (Brasil)](howto/pt.md) · [Polski](howto/pl.md) · [Русский](howto/ru.md) · [Suomi](howto/fi.md) · [Cymraeg](howto/cy.md)

You need a free GitHub account. That is all.

1. Look at the [overview](https://spock55000.github.io/stnh-reports/) first. Search for the event ID, the key or a word from the text. Is your bug already there? Open it on GitHub and give it a 👍, or add a comment if you know more. Please do not write a new report.
2. Open [**New report**](https://spock55000.github.io/stnh-reports/new.html) and choose **Bug** or **Suggestion**. While you type, the page shows similar reports. At the end it opens GitHub with your text, there you add pictures and files and click **Create**. Test plans and the forms of GitHub itself are [here](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Fill in the form. English, please. Only the fields with a red star are required.
   - **Mod version:** your version, with its edition: `release` or `beta`. Not in the list? Choose **other (release)** or **other (beta)** and write it into the next field.
   - **Tags:** the same as in the Discord forum, you can choose several
   - **Summary:** one or two sentences
   - **Problem:** numbered steps, then what happens
   - **Cause** and **Suggested fix:** only if you know them
   - **Screenshots:** click into the field and press **Ctrl + V**
   - **Attachments:** open [Files for your report](https://spock55000.github.io/stnh-reports/files.html), choose your files and drag the new `.zip` into the field. The page takes names out. We need `error.log`, for problems with events also `game.log`, both from `Documents/Paradox Interactive/Stellaris/logs`.
   - **Crash?** Then we need the newest folder in `Documents/Paradox Interactive/Stellaris/crashes`, on the same page. Never upload `minidump.dmp`, it can contain your account.
   - **Save game:** say which ones you have. You can send one with the same page.
4. Click **Create**. After a minute or two the report is on the overview page.

**Everything here is public.** No real names, no paths with your user name, save games only without player names.

## What the colours mean

| Colour | Status | Meaning |
|---|---|---|
| ● dark orange | Open | New, nobody has looked at it yet |
| ◉ yellow | Seen | A developer has seen it, nothing decided yet |
| ◉ yellow | Confirmed | The bug exists, nothing decided yet |
| ? dark blue | Question | The team has a question, please answer in the comments |
| → light blue | To be Fixed | The team wants to fix it |
| → light blue | Fixed in Dev | Fixed by the developers, not in the players' version yet |
| → light blue | Pending Beta Testing | Please retest in the beta and write a comment |
| ◐ purple | Partly Fixed | The bug is gone in some cases and still there in others |
| ✓? light green | Tester Says Fixed | A tester does not see the bug any more, the team has not closed it yet |
| ✓ green | Fixed | Solved, with date and version |
| ✗ wine red | Working as Intended | Not a bug, it is meant to be like this |
| ✗ wine red | User Error | Not a bug in the mod |
| ✗ wine red | Rejected | Will not be changed |
| = grey | Duplicate | Already reported, see the linked issue |

**Too colourful?** Above the list you can switch from *Look: colourful* to *Look: calm*. It only counts for you, in this browser.

## For testers

**Please check again:** this filter on the overview shows open reports from older versions. If you see one of them in the newest version, or not any more, write a comment.

**Tested a fix?** Write a comment that starts with `works now` or `still there`, with the version if you like. The overview counts them. After a fix, `works now` turns the report light green. Both in one comment, for example for two maps, turn it purple. It stays open until the team closes it.

**Test plans:** the developers list points to check. Answer with a comment, one line per point: `1.1 ok`, `1.1 bug what happened` or `1.1 skip`. `Taking: 1.1` tells the others that you are testing a point, `Giving back: 1.1` frees it again.

**AI is a tool, not proof.** Did an AI find the bug? Please look in the game first. If you cannot, choose *An AI or a tool told me* under *Found by*. The report then gets a mark and stands below the others until somebody has checked it.

**You use the tool A.R.G.U.S.?** It can send the report itself, [here is how](https://spock55000.github.io/stnh-reports/argus.html).

GitHub tells you by mail or in the bell icon when somebody answers.
