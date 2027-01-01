# Näin ilmoitat viasta

[English](../HOWTO.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Italiano](it.md) · [Português (Brasil)](pt.md) · [Polski](pl.md) · [Русский](ru.md) · Suomi · [Cymraeg](cy.md)

*Käännetty tekoälyllä, äidinkielinen puhuja ei ole tarkistanut.*

Tarvitset vain ilmaisen GitHub-tilin.

1. Katso ensin [yleiskatsaus](https://spock55000.github.io/stnh-reports/). Etsi tapahtuman ID:llä, avaimella tai jollakin tekstin sanalla. Onko vikasi jo siellä? Avaa se GitHubissa ja anna sille 👍, tai lisää kommentti, jos tiedät enemmän. Älä kirjoita silloin uutta raporttia.
2. Avaa [**Uusi raportti**](https://spock55000.github.io/stnh-reports/new.html) ja valitse **Vika** tai **Ehdotus**. Kirjoittaessasi sivu näyttää samankaltaisia raportteja. Lopuksi se avaa GitHubin tekstisi kanssa. Lisää siellä kuvat ja tiedostot ja napsauta **Create**. Testaussuunnitelmat ja GitHubin omat lomakkeet ovat [täällä](https://github.com/Spock55000/stnh-reports/issues/new/choose).
3. Täytä lomake englanniksi. Vain punaisella tähdellä merkityt kentät ovat pakollisia.
   - **Mod version:** versiosi ja sen julkaisu: `release` (tavallinen versio) tai `beta`. Eikö se ole luettelossa? Valitse **other (release)** tai **other (beta)** ja kirjoita versio seuraavaan kenttään.
   - **Tags:** samat tunnisteet kuin Discord-foorumilla, voit valita useita
   - **Summary:** yksi tai kaksi virkettä
   - **Problem:** numeroidut vaiheet ja sitten se, mitä tapahtuu
   - **Cause** (syy) ja **Suggested fix** (korjausehdotus): vain jos tiedät ne
   - **Screenshots:** napsauta kenttää ja paina **Ctrl + V**
   - **Attachments:** avaa [Tiedostot raporttiisi](https://spock55000.github.io/stnh-reports/files.html), valitse tiedostosi ja vedä uusi `.zip` kenttään. Sivu poistaa nimet. Tarvitsemme tiedoston `error.log` ja tapahtumiin liittyvissä ongelmissa myös tiedoston `game.log`, molemmat kansiosta `Documents/Paradox Interactive/Stellaris/logs`.
   - **Kaatuiko peli?** Silloin tarvitsemme uusimman kansion paikasta `Documents/Paradox Interactive/Stellaris/crashes`, saman sivun kautta. Älä koskaan lähetä tiedostoa `minidump.dmp`, se voi sisältää tilisi tietoja.
   - **Save game:** kerro, mitä tallennuksia sinulla on. Voit lähettää sellaisen saman sivun avulla.
4. Napsauta **Create**. Minuutin tai kahden kuluttua raportti on yleiskatsauksessa.

**Kaikki täällä on julkista.** Ei oikeita nimiä, ei polkuja, joissa on käyttäjänimesi, ja tallennukset vain ilman pelaajien nimiä.

## Mitä värit tarkoittavat

| Väri | Tila | Merkitys |
|---|---|---|
| ● tummanoranssi | Open | Uusi, kukaan ei ole vielä katsonut sitä |
| ◉ keltainen | Seen | Kehittäjä on nähnyt sen, mitään ei ole vielä päätetty |
| ◉ keltainen | Confirmed | Vika on olemassa, mitään ei ole vielä päätetty |
| ? tummansininen | Question | Tiimillä on kysymys, vastaa kommenteissa |
| → vaaleansininen | To be Fixed | Tiimi aikoo korjata sen |
| → vaaleansininen | Fixed in Dev | Kehittäjät ovat korjanneet sen, mutta se ei ole vielä pelaajien versiossa |
| → vaaleansininen | Pending Beta Testing | Testaa uudelleen betassa ja kirjoita kommentti |
| ◐ violetti | Partly Fixed | Vika on poissa joissakin tapauksissa ja yhä jäljellä toisissa |
| ✓? vaaleanvihreä | Tester Says Fixed | Testaaja ei enää näe vikaa, tiimi ei ole vielä sulkenut sitä |
| ✓ vihreä | Fixed | Ratkaistu, päivämäärä ja versio mukana |
| ✗ viininpunainen | Working as Intended | Ei vika, näin on tarkoitus |
| ✗ viininpunainen | User Error | Ei modin vika |
| ✗ viininpunainen | Rejected | Ei muuteta |
| = harmaa | Duplicate | Jo ilmoitettu, katso linkitetty raportti |

**Liian värikästä?** Luettelon yläpuolella voit vaihtaa *Ulkoasu: värikäs* muotoon *Ulkoasu: rauhallinen*. Se koskee vain sinua ja tätä selainta.

## Testaajille

**Tarkista uudelleen:** tämä yleiskatsauksen suodatin näyttää avoimet raportit vanhemmista versioista. Jos näet jonkin niistä uusimmassa versiossa tai et näe sitä enää, kirjoita kommentti.

**Testasitko korjauksen?** Kirjoita kommentti, jonka alussa on `works now` (toimii nyt) tai `still there` (yhä jäljellä), halutessasi myös versio. Yleiskatsaus laskee ne. Korjauksen jälkeen `works now` muuttaa raportin vaaleanvihreäksi. Molemmat samassa kommentissa, esimerkiksi kahdelle kartalle, muuttavat sen violetiksi. Se pysyy avoinna, kunnes tiimi sulkee sen.

**Testaussuunnitelmat:** kehittäjät luettelevat tarkistettavia kohtia. Vastaa kommentilla, yksi rivi kohtaa kohden: `1.1 ok`, `1.1 bug mitä tapahtui` tai `1.1 skip`. `Taking: 1.1` kertoo muille, että testaat kohtaa, `Giving back: 1.1` vapauttaa sen.

**Tekoäly on työkalu, ei todiste.** Löysikö tekoäly virheen? Katso ensin pelistä. Jos se ei onnistu, valitse kohdassa ”Löydetty” vastaus ”Tekoäly tai työkalu väittää niin”. Ilmoitus saa merkinnän ja on muiden alapuolella, kunnes joku on tarkistanut sen.

**Käytätkö A.R.G.U.S.-työkalua?** Se voi lähettää raportin itse, [näin se toimii](https://spock55000.github.io/stnh-reports/argus.html).

GitHub ilmoittaa sinulle sähköpostilla tai kellokuvakkeessa, kun joku vastaa.
