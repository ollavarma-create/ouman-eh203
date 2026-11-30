# Ouman EH-203 Manager — käyttöohje

[English](USER_GUIDE.md) · [Projektin README](../README.md) · [Alpha-testaus](ALPHA_TESTING.md)

Versio 0.1.0a1 on riippumaton Ouman EH-203 -lämmönsäätimen hallintasovelluksen ensimmäinen alpha. Se ei korvaa säädintä, sen hälytyksiä eikä asennuksen turvajärjestelmiä. Kirjoitusmenetelmien testattu lähtökohta on firmware 2.15 eristetyllä säätimellä. Kuormitetun järjestelmän toiminnallista hyväksyntätestausta tai muiden firmwareversioiden kirjoituskäyttäytymistä ei ole varmennettu.

## 1. Asennus ja liittäminen

Julkaistut paketit löytyvät [Releases-sivulta](https://github.com/ollavarma-create/ouman-eh203/releases), kun ne ovat saatavilla. Työnkulun testiartefakti ei vielä ole hyväksytty julkaisu.

- **Linux x86-64:** tallenna AppImage paikalliselle levylle, anna suoritusoikeus (`chmod +x <tiedosto>.AppImage`) ja käynnistä. Jos FUSE puuttuu, kokeile tarvittaessa `./<tiedosto>.AppImage --appimage-extract-and-run`, mikäli paketti tukee sitä. Sarjaportin käyttö vaatii oikeudet laitetiedostoon. Tarkista esimerkiksi `ls -l /dev/ttyUSB0` ja ryhmäjäsenyytesi; käytä jakelun mukaista sarjaporttiryhmää ja kirjaudu uudelleen sisään ryhmämuutoksen jälkeen. Älä käynnistä sovellusta root-käyttäjänä.
- **Windows x64:** pura koko portable ZIP paikalliseen kirjoituskelpoiseen kansioon ja käynnistä sen EXE. Älä käynnistä suoraan ZIP-tiedostosta. Asenna tarvittaessa sovittimen valmistajan ajuri. Tarkista Laitehallinnasta Portit (COM ja LPT) ja laitteen tila. Sovellus ei asenna ajureita.
- **Lähdekoodista:** katso [README](../README.md).

Käytä oikeita RS-232-jännitetasoja tukevaa USB–RS232-sovitinta ja säätimen dokumentoitua natiivia RS-232-liitäntää. Asetukset ovat 4800 baud, 8N1, ei vuonohjausta. Kyseessä ei ole Modbus RTU. Älä liitä TTL-sovitinta tai GPIO:ta suoraan äläkä arvaa liitinnastoja. Älä muuta jännitteisiä kytkentöjä. Noudata valmistajan asennusohjetta ja katso [laitteistomuistiinpanot](HARDWARE.md).

## 2. Ensimmäinen käynnistys ja toimintatilat

Valitse kieleksi fi tai en. Sovellus ei avaa yhteyttä automaattisesti käynnistyessään.

| Toimintatila | Käyttötarkoitus |
| --- | --- |
| Sarjaportti | Oletus; yhteys fyysiseen säätimeen käyttäjän käynnistämällä toiminnolla |
| Oletussimulaattori | Esittely ja käytönvalvonta ilman laitetta; ei kirjoituskohde |
| Simulaattori varmuuskopiosta | Tuetun modernin lohkorakenteen varmuuskopion tai simulaation paikallinen muokkaaminen |

Ensimmäiseksi voit valita Oletussimulaattorin, painaa Käynnistä valvonta ja tarkastella Käytönvalvonta- ja Lämmityskäyrät-välilehtiä. Pysäytä lopuksi valvonta. Asetusten ja käyrien kirjoituspainikkeet ovat tässä tilassa tarkoituksellisesti poissa käytöstä.

Fyysistä laitetta käytettäessä valitse todellinen sarjaportti, esimerkiksi /dev/ttyUSB0 tai COM3 (vain esimerkkejä). Päivitä porttilista tarvittaessa ja paina Testaa yhteys. Sulje muut porttia käyttävät ohjelmat. Onnistunut yhteystesti ei vielä osoita täyttä firmwareyhteensopivuutta.

## 3. Käytönvalvonta

Käynnistä valvonta näyttää saatavilla olevia lämpötiloja, laskennallisia tavoitearvoja, tilatietoja ja säätökäyriä. L1 ja L2 ovat lämmityspiirejä, LV käyttövesi. Kaikki asennukset eivät käytä molempia lämmityspiirejä. Puuttuva, vanhentunut tai virheellinen mittaus ei ole todellinen lämpötila. Sovellus ei korvaa säätimen hälytyksiä.

Lämmityskäyrät-välilehti näyttää valvonnan aikana käyrät ja saatavilla olevat mitatun menoveden ja tavoitteen merkinnät. Pysäytä valvonta ennen asetusten muokkaamista. Asetustoiminnot avaavat sarjaportin itse.

## 4. Varmuuskopiointi ja vertailu

Avaa Asetusten hallinta → Ota varmuuskopio ja valitse uusi JSON-tiedosto. Täysi kaappaus lukee 256 ID:tä (0–255). Tunnetussa 2.15/2.16-rakenteessa 72 hyväksytään ja 184 hylätään; käyttämättömien ID:iden hylkäys on normaalia. Kehykset ja tiedoston eheys tarkistetaan. Keskeneräinen tai virheellinen kaappaus ei ole varmennettu varmuuskopio.

Avaa varmuuskopio näyttää nimetyt asetukset ja raakadatan. Vertaa varmuuskopioon vertailee varmennettuja kaappauksia myös eri firmwareversioiden ja sarjanumeroiden välillä; tuntemattomat rakenteet vain raakadatasisältönä. Asetuserot näyttää tunnettujen parametrien muutokset. Raakadataeroissa voi olla mittauksia, kellotietoja, laiteidentiteettiä ja tuntemattomia tietoja. Nolla tunnettua asetuseroa ei takaa koko konfiguraation yhtäläisyyttä. Tulosta / Vie asetukset -toiminnolla voi säilyttää ihmisen luettavan asetustiedon.

Säilytä alkuperäinen JSON erikseen ja dokumentoi asennuskohtaiset kytkennät, toimintatilat, aikaohjelmat sekä GSM/SMS-asetukset myös käsin. Älä palauta käytössä olevaa säädintä tehdasasetuksiin vain testataksesi varmuuskopion palautusta.

## 5. Laitteen asetusten muokkaaminen

Pysäytä valvonta ja valitse Sarjaportti → Asetusten hallinta → Laitteen asetukset → Lue laitteen asetukset. Firmware 2.15 käyttää 72 ID:n profiilia; varmentamattoman kirjoitusfirmwaren kohdalla tehdään täysi kartoitus. Kun muokattavien suodatin poistetaan, näkyvissä on 87 tunnettua parametria. Suodatettuna näkyy 34 muokkauskandidaattia. Tämä ei takaa kaikkien arvojen tai siirtymien kirjoitettavuutta.

Hae parametria ja muokkaa paikallista luonnosta kynäpainikkeella. Käsin muutettavan parametrin infopainike näyttää saatavilla olevan LCD-valikkopolun ja ohjeen. Tarkista nykyinen ja ehdotettu arvo sekä validointitulos. Rajattu siirtymä tarkoittaa tiettyä sallittua muutossuuntaa, ei vapaata arvoaluetta.

Valitse Esikatsele ja kirjoita. Tavallisen vahvistusdialogin oletus on Peruuta. Sovellus ottaa turvakaappauksen, tarkistaa laiteidentiteetin ja lähtötilan, kirjoittaa muuttuvat lohkot ja varmentaa takaisinluvun. Journalointi tallennetaan paikallisesti. Älä irrota kaapelia tai katkaise virtaa toiminnon aikana.

## 6. Lämmityskäyrien muokkaaminen

Pysäytä valvonta, valitse Sarjaportti tai ladattu varmuuskopiosimulaattori ja avaa Lämmityskäyrät → Lue ja muokkaa lämmityskäyriä → Lue lämmityskäyrät.

Valitse L1:n tai L2:n alta Muokkaa käyrää. Siirrä pisteitä hiirellä tai syötä kokonaisasteet numeerisesti. Vihreä on alkuperäinen käyrä, oranssi luonnos. Hyväksy luonnos ei vielä kirjoita mitään. Esikatsele ja kirjoita vahvistaa muutoksen; Hylkää luonnos peruuttaa paikalliset muutokset.

Kirjoittaminen tukee olemassa olevaa viisipistetilaa molemmilla piireillä, yhtä piiriä transaktiota kohti, kiinteitä ulkolämpötilan päätepisteitä −20/+20 °C, kasvavia X-koordinaatteja sekä laskevia tai vaakasuoria menoveden arvoja testatulla 15–70 °C alueella. Tämä on protokollatestien raja, ei jokaisen asennuksen turvallinen lämpötila-alue. Kolmipistekäyriä voi tarkastella, mutta niiden kirjoittaminen ja käyrätyypin muuttaminen eivät kuulu tähän editoriin. Käyrien peiliarvot tarkistetaan takaisinluvussa.

## Kirjoittaminen ja turvallisuus

| Toimenpide | Alpha-version menettely |
| --- | --- |
| 2.15:n viisipistekäyrät, L1-huoneasetus, käyttöveden asetus ja L1/L2-rinnakkaissiirto | Painikevahvistus sekä asennusrajojen ja toiminnan tarkistus |
| Muut sallitut parametrit, kuten PID, hälytys-, rele- ja pumppuasetukset, sekä niitä sisältävät yhdistelmämuutokset | Eristetty kohdelaite, kuormat irrotettu; BENCH |
| Varmentamaton firmware | Täysi vastaava lukuprofiili, yksi parametri/koordinaatti kerrallaan, eristetty laite; BENCH EXPERIMENTAL |
| Adaptiivinen palautus | Eristetty, modernin lohkorakenteen kohdelaite, kuormat irrotettu; BENCH; testaamattoman firmwaren erillinen hyväksyntä |

Tavallinen vahvistus on rajattu alpha-version käyttöpolitiikka, joka perustuu eristetyllä laitteella tehtyihin kirjoituskokeisiin. Se **ei ole hyväksyntä kuormitetun järjestelmän turvallisuudelle**. Huomioi asennuksen ja valmistajan rajat, esimerkiksi lattialämmityksen lämpötilarajat ja käyttöveden palovammariski. Tee alpha-kirjoituskokeet eristetyllä varalaitteella, älä ohita turvatoimintoja. Epävarmassa tilanteessa käytä vain lukutoimintoja ja säätimen omaa käyttöliittymää.

Firmware on tunnistetieto, ei sallittujen versioiden lista. Testaamattomasta versiosta näytetään varoitus toiminnan mahdollisesta epävakaudesta. Kokeellinen muokkaus edellyttää täydessä kartoituksessa samoja hyväksyttyjä ID:itä ja lohkopituuksia. Tämä ei todista parametrien merkitysten yhtäläisyyttä. Rakennepoikkeama estää kirjoittamisen. Versiossa 1.43 havaittu vanha rakenne tukee alustavaa asetusten ja kolmipistekäyrien lukemista.

## 7. Asetusten palauttaminen

Käytä eristettyä varalaitetta, jonka kuormat on irrotettu. Valmistele anturi- ja asennuskohtainen konfiguraatio säätimen omista valikoista valmistajan ohjeiden mukaisesti. Avaa Asetusten hallinta → Palautussuunnitelma. Valitse lähde-JSON, lue kohdelaitteen nykyiset asetukset ja tarkista suunnitelma. Erillinen turvavarmuuskopio tallennetaan. Vahvista laite- ja firmware-erot vain, jos kohde on varmasti oikea.

Lähteen ja kohteen on vastattava samaa täydellistä modernia lohkorakennetta; 2.15:n ulkopuolella tarvitaan erillinen kokeellisen käytön hyväksyntä. Adaptiivinen palautus palauttaa riippumattomia tuettuja asetuksia, vaikka kaikkia ei voitaisi kirjoittaa. Tarkista lopputulos ja tekniset tiedot. Osittain onnistunut voi tarkoittaa myös sitä, että kaikki 87 tunnettua asetusta vastaavat tavoitetta, mutta esimerkiksi mittausreititys pitää tarkistaa käsin. Älä kopioi tuntemattomia tavuja, identiteettiä tai mittausreititystä sokkona. GSM/SMS-palautus on puutteellinen. Tarkista LCD, anturit, piirien toimintatilat, aikaohjelmat ja käsin tehtävät muutokset ennen käyttöönottoa.

Takaisinluku kertoo havaitun tilan, ei muutoksen pysyvyyttä eikä fyysisen järjestelmän toimivuutta. Tarkista pysyvyys eristetyllä laitteella hallitun uudelleenkäynnistyksen jälkeen ottamalla uusi varmuuskopio ja vertaamalla sitä lähteeseen. Älä keskeytä kirjoitusta.

## 8. Ongelmatilanteet ja käsikirja

- Porttia ei löydy: tarkista sovitin, ajuri, käyttöoikeudet ja porttilista.
- Yhteystesti epäonnistuu: tarkista kaapeli ja liitäntä valmistajan ohjeesta sekä ettei toinen ohjelma varaa porttia.
- Kirjoitus keskeytyy tai arvo ei muutu: älä toista kirjoitusta automaattisesti. Lue todellinen tila uudelleen, tarkista LCD ja journalointi sekä käytä tarvittaessa käsin tehtävää palautusta.
- Lämmitysjärjestelmän toiminta poikkeaa odotetusta: varmista turvallinen toiminta ja tarvittaessa huollon apu. Älä luota PC-sovellukseen turvajärjestelmänä.
- Käsikirja puuttuu: avaa hammasratas eli dokumentaatioasetukset, tuo oma PDF tai lataa määritellystä valmistajan osoitteesta. Sivunumerot voivat vaihdella painoksen mukaan. Valmistajan PDF:iä ei jaella sovelluksen mukana.

Sovellus näyttää turvakaappausten ja journalien paikalliset polut. Säilytä ne yksityisinä, koska niissä voi olla sarjanumeroita, asennustietoja ja mahdollisesti GSM-tietoja. Käytä virheraportissa [alpha-testauksen ohjetta](ALPHA_TESTING.md).

[README](../README.md) · [Laitteisto](HARDWARE.md) · [Adaptiivinen palautus](ADAPTIVE_RESTORE.md)
