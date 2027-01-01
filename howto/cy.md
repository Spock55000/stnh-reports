# Sut i adrodd am wall

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Italiano](it.md) · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · [Suomi](fi.md) · Cymraeg

*Cyfieithwyd gydag AI, heb ei wirio gan siaradwr brodorol.*

Dim ond cyfrif GitHub am ddim sydd ei angen arnoch.

1. Edrychwch ar y [trosolwg](https://spock55000.github.io/stnh-reports/) yn gyntaf. Chwiliwch am ID y digwyddiad, yr allwedd neu air o'r testun. Ydy eich gwall yno eisoes? Agorwch ef ar GitHub a rhowch 👍 iddo, neu ychwanegwch sylw os ydych yn gwybod mwy. Peidiwch ag ysgrifennu adroddiad newydd wedyn.
2. Agorwch [**Adroddiad newydd**](https://spock55000.github.io/stnh-reports/new.html) a dewiswch **Gwall** neu **Awgrym**. Wrth i chi deipio, mae'r dudalen yn dangos adroddiadau tebyg. Ar y diwedd mae'n agor GitHub gyda'ch testun, yno rydych yn ychwanegu lluniau a ffeiliau ac yn clicio **Create**. Mae cynlluniau profi a ffurflenni GitHub ei hun [yma](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Llenwch y ffurflen, yn Saesneg os gwelwch yn dda. Dim ond y meysydd â seren goch sy'n rhaid eu llenwi.
   - **Mod version:** eich fersiwn, gyda'i rifyn: `release` (fersiwn arferol) neu `beta`. Ddim yn y rhestr? Dewiswch **other (release)** neu **other (beta)** ac ysgrifennwch y fersiwn yn y maes nesaf.
   - **Tags:** yr un tagiau ag yn fforwm Discord, gallwch ddewis sawl un
   - **Summary:** un neu ddwy frawddeg
   - **Problem:** camau wedi'u rhifo, yna beth sy'n digwydd
   - **Cause** (achos) a **Suggested fix** (ateb awgrymedig): dim ond os ydych yn eu gwybod
   - **Screenshots:** cliciwch yn y maes a phwyswch **Ctrl + V**
   - **Attachments:** agorwch [Ffeiliau ar gyfer eich adroddiad](https://spock55000.github.io/stnh-reports/files.html), dewiswch eich ffeiliau a llusgwch y `.zip` newydd i'r maes. Mae'r dudalen yn tynnu enwau. Mae angen `error.log` arnom, ac ar gyfer problemau gyda digwyddiadau `game.log` hefyd, y ddau o `Documents/Paradox Interactive/Stellaris/logs`.
   - **Y gêm wedi chwalu?** Yna mae angen y ffolder ddiweddaraf yn `Documents/Paradox Interactive/Stellaris/crashes` arnom, ar yr un dudalen. Peidiwch byth ag uwchlwytho `minidump.dmp`, gall gynnwys eich cyfrif.
   - **Save game:** dywedwch pa rai sydd gennych. Gallwch anfon un gyda'r un dudalen.
4. Cliciwch **Create**. Ar ôl munud neu ddau mae'r adroddiad yn y trosolwg.

**Mae popeth yma'n gyhoeddus.** Dim enwau go iawn, dim llwybrau gyda'ch enw defnyddiwr, a gemau wedi'u cadw heb enwau chwaraewyr yn unig.

## Beth mae'r lliwiau'n ei olygu

| Lliw | Statws | Ystyr |
|---|---|---|
| ● oren tywyll | Open | Newydd, does neb wedi edrych arno eto |
| ◉ melyn | Seen | Mae datblygwr wedi'i weld, does dim wedi'i benderfynu eto |
| ◉ melyn | Confirmed | Mae'r gwall yn bodoli, does dim wedi'i benderfynu eto |
| ? glas tywyll | Question | Mae gan y tîm gwestiwn, atebwch yn y sylwadau |
| → glas golau | To be Fixed | Mae'r tîm am ei drwsio |
| → glas golau | Fixed in Dev | Wedi'i drwsio gan y datblygwyr, ond ddim yn fersiwn y chwaraewyr eto |
| → glas golau | Pending Beta Testing | Profwch eto yn y beta ac ysgrifennwch sylw |
| ◐ porffor | Partly Fixed | Mae'r gwall wedi mynd mewn rhai achosion ac yn dal yno mewn eraill |
| ✓? gwyrdd golau | Tester Says Fixed | Nid yw profwr yn gweld y gwall mwyach, nid yw'r tîm wedi'i gau eto |
| ✓ gwyrdd | Fixed | Wedi'i ddatrys, gyda dyddiad a fersiwn |
| ✗ coch gwin | Working as Intended | Nid gwall yw hwn, fel hyn y mae i fod |
| ✗ coch gwin | User Error | Nid gwall yn y mod |
| ✗ coch gwin | Rejected | Ni fydd yn cael ei newid |
| = llwyd | Duplicate | Wedi'i adrodd eisoes, gweler yr adroddiad cysylltiedig |

**Gormod o liw?** Uwchben y rhestr gallwch newid o *Golwg: lliwgar* i *Golwg: tawel*. Dim ond i chi ac yn y porwr hwn y mae'n berthnasol.

## I brofwyr

**Gwiriwch eto:** mae'r hidlydd hwn ar y trosolwg yn dangos adroddiadau agored o fersiynau hŷn. Os gwelwch un ohonynt yn y fersiwn diweddaraf, neu os nad yw yno mwyach, ysgrifennwch sylw.

**Wedi profi ateb?** Ysgrifennwch sylw sy'n dechrau gyda `works now` (yn gweithio nawr) neu `still there` (yn dal yno), gyda'r fersiwn os hoffech. Mae'r trosolwg yn eu cyfrif. Ar ôl trwsio, mae `works now` yn troi'r adroddiad yn wyrdd golau. Mae'r ddau mewn un sylw, er enghraifft ar gyfer dau fap, yn ei droi'n borffor. Mae'n aros ar agor nes i'r tîm ei gau.

**Cynlluniau profi:** mae'r datblygwyr yn rhestru pwyntiau i'w gwirio. Atebwch gyda sylw, un llinell i bob pwynt: `1.1 ok`, `1.1 bug beth ddigwyddodd` neu `1.1 skip`. Mae `Taking: 1.1` yn dweud wrth y lleill eich bod yn profi pwynt, mae `Giving back: 1.1` yn ei ryddhau.

**Offeryn yw AI, nid prawf.** Ai AI ddaeth o hyd i'r nam? Edrych yn y gêm yn gyntaf. Os na elli di, dewisa “AI neu offeryn sy'n dweud” o dan “Sut y cafodd ei ganfod”. Mae'r adroddiad wedyn yn cael marc ac yn sefyll o dan y lleill nes bod rhywun wedi'i wirio.

**Ydych chi'n defnyddio'r offeryn A.R.G.U.S.?** Gall anfon yr adroddiad ei hun, [dyma sut](https://spock55000.github.io/stnh-reports/argus.html).

Mae GitHub yn rhoi gwybod i chi drwy e-bost neu yn eicon y gloch pan fydd rhywun yn ateb.
