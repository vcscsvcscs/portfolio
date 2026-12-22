+++
draft = false
date = 2026-12-22T20:00:00+01:00
title = "hampter.party: Go-kielellä tehty pikkuotusten moninpelimätkintä, jota pyöritetään läppärillä"
summary = "Tykästyin hampter-meemiin, ostin verkkotunnuksen hampter.party ja tein sille kaveriksi partypelin: ilmaisen pikkuotusten moninpelimätkinnän, joka on kirjoitettu Go-kielellä Ebitengineä käyttäen ja jota tarjoillaan Kubernetes-solmuna toimivalta läppäriltä."
tags = ["go", "ebitengine", "gamedev", "webassembly", "kubernetes", "grafana", "cloudflare", "self-hosting"]
categories = ["projects"]
+++

## Kaikki alkoi verkkotunnuksesta

Halusin tehdä partypelin, ja pidän kovasti **hampter**-meemistä. Niinpä ostin verkkotunnuksen **hampter.party**, ja sen jälkeen ainoa järkevä vaihtoehto oli tehdä itse peli.

Lopputulos on pelattavissa osoitteessa [hampter.party](https://hampter.party/). Peli on ilmainen ja toimii selaimessa tietokoneilla, puhelimilla ja tableteilla. Mitään ei tarvitse ladata eikä tiliä luoda: kirjoitat nimen ja pelaat.

![Otuksia, palava grilli ja jättimäinen oranssi kissa hampter.partyn Backyard-kartassa](/images/hampter-party.png)

## Pienet eläimet, suuret kaunat

hampter.party on verkossa pelattava tasohyppelymätkintä, johon mahtuu jopa **20 pelaajaa**. Valitset yhden 15 otuksesta, joiden joukossa on niin hamstereita ja marsuja kuin degu ja oravakin, ja keräät pisteitä hyppäämällä muiden pelaajien pään päälle. Otusten välillä ei ole pelillisiä eroja, joten valinnassa on kyse puhtaasti siitä, mikä niistä on söpöin.

Erä kestää kolme minuuttia, ja muutama asia pitää huolen siitä, ettei meno pysy siistinä:

- **Kuusi karttaa**, joista jokaisessa on oma kodin vaaranpaikkansa, kuten pesukone, joka tulvittaa kodinhoitohuoneen, tai grilli, joka sytyttää takapihan tuleen.
- **Tehostimet**, joita putoilee kattoputkista, muun muassa syljettäviä siemeniä, ilmapallo ja löyhkäpilvi.
- **FELINE**, jättikissa, joka tupsahtaa paikalle ja jahtaa lähintä otusta, kunnes pelaajat ajavat sen tiehensä pomppimalla sen päällä.
- **Yhteistyöhetket**, jolloin huoneellinen kilpailijoita joutuu muutaman sekunnin ajan puhaltamaan yhteen hiileen, esimerkiksi istumalla pesukoneen kannella.

Jos muita ei ole linjoilla, botit täydentävät huoneen neljään pelaajaan. Kaveriporukan erää varten voit aloittaa yksityisen pelin ja jakaa sen kuusimerkkisen koodin.

## Kaikki Go-kielellä

Koko peli on kirjoitettu **Go**-kielellä, niin asiakas- kuin palvelinpuolikin. Pelimoottorina on [Ebitengine](https://ebitengine.org/), paremmin nimellä **Ebiten** tunnettu Go-kielen 2D-pelimoottori.

Ebitengine osaa kääntää pelin **WebAssemblyksi**, mikä sopii partypeliin erinomaisesti. Asennukseksi riittää linkin avaaminen, joten kaverin saa mukaan sekunneissa. Lisäksi voin työstää pelin molempia puolia yhdellä kielellä ja samoilla työkaluilla.

## Läppäri Kubernetes-solmuna

Taustajärjestelmä ei pyöri datakeskuksessa. Se pyörii **läppärillä**, joka toimii **Kubernetes**-solmuna.

Läppäri on yllättävän järkevä pieni palvelin. Se on hiljainen, kuluttaa vähän sähköä, ja sen akku kantaa lyhyen sähkökatkon yli. Kubernetesin ansiosta voin kohdella sitä kuin mitä tahansa muuta ympäristöä: määrittelen, mitä pitää olla käynnissä, ja klusteri pitää sen käynnissä.

Kokoonpanossa on kolme pääosaa:

- **Käyttöliittymän hostaus:** Cloudflare. Tarjoilee sivun ja pelin WebAssembly-käännöksen.
- **Taustajärjestelmä:** Go Kubernetesissa, läppärillä. Pyörittää pelin moninpelipuolta.
- **Valvonta:** Grafana. Näyttää, miten järjestelmä voi.

**Cloudflare** hostaa käyttöliittymää, joten suurimman latauksen, itse pelin, ei koskaan tarvitse kulkea kotiyhteyteni kautta. Taustajärjestelmään otetaan yhteys **Cloudflare Tunnelin** kautta. Tunneli avataan sisältäpäin, ulospäin suuntautuvana yhteytenä kotiverkostani Cloudflareen, joten läppäri on pelaajien tavoitettavissa ilman julkista IP-osoitetta tai reitittimestä avattua porttia.

**Grafana** hoitaa valvonnan. Kun palvelimena on kotona oleva läppäri, on mukava nähdä, miten se pärjää, ilman että täytyy kävellä viereen kuuntelemaan tuuletinta.

Kääntöpuoli on selvä: yksi ainoa läppäri on yksittäinen vikaantumispiste. Kun kyse on ilmaisesta hamsteriaiheisesta partypelistä, se sopii minulle hyvin.

## Tilaa isommille bileille

Go-palvelin on kirjoitettu niin, että sitä voi ajaa yhtenä tai useana instanssina. Jokainen pelihuone pyörii omassa **goroutinessaan**, joka päivittää peliä 60 kertaa sekunnissa, ja yhteen instanssiin mahtuu enintään 50 huonetta. Kun se ei riitä, työn voi jakaa usealle instanssille, jotka muodostavat Kubernetesissa **StatefulSetin**:

- **Jokainen peli kuuluu yhdelle podille.** Peli on kyseisen podin muistissa, ja pelin tunniste alkaa podin numerolla, joten kaikki muut podit tietävät, mistä peli löytyy.
- **Mikä tahansa podi voi ottaa vastaan kenet tahansa pelaajan.** Jos tunneli ohjaa pelaajan podille, jossa hänen pelinsä ei ole käynnissä, tämä podi välittää WebSocket-yhteyden sille podille, jossa peli pyörii.
- **Podit löytävät toisensa.** Ne selvittävät muiden podien osoitteet Kubernetesin DNS:n avulla ja yhdistävät pelilistansa, joten pelaajat näkevät yhden yhteisen aulan, vaikka sen taustalla ei ole jaettua tietokantaa.
- **Podit sammutetaan hellävaraisesti.** Sammumassa oleva podi ei enää ota vastaan uusia pelejä, vaan varoittaa pelaajiaan ja odottaa heidän poistumistaan enintään viisi minuuttia.

Suuremmassa klusterissa **Horizontal Pod Autoscaler** voi lisätä ja poistaa podeja suorittimen kuormituksen mukaan. Läppärillä en käytä sitä, vaan ajan vain yhtä podia, koska samalle koneelle lisätyt podit eivät toisi lisää kapasiteettia. Jos bileet joskus kasvavat läppärille liian suuriksi, voin liittää klusteriin toisen koneen ja skaalata palvelimen usealle podille muuttamatta pelin koodia.

## Tule litistämään joku

Ostin verkkotunnuksen meemin takia, ja lopulta käsissäni oli reaaliaikainen moninpeli sekä sen infrastruktuuri ja valvonta. Samassa projektissa yhdistyvät pelikehitys ja pilvitekniikka, ja onhan siinä myös jättikissa.

Nappaa muutama kaveri mukaan, valitse otus ja varo kissaa.

[Pelaa hampter.party-peliä](https://hampter.party/) · [Näin pelaat](https://hampter.party/how-to-play)
