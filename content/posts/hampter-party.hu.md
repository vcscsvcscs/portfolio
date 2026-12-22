+++
draft = false
date = 2026-12-22T20:00:00+01:00
title = "hampter.party: többjátékos állatkás bunyó Go nyelven, egy laptopról kiszolgálva"
summary = "Megtetszett a hampter mém, megvettem a hampter.party domaint, és készítettem hozzá egy partijátékot: ingyenes, többjátékos bunyót apró állatkákról, amely Go nyelven, Ebitengine-nel íródott, és egy Kubernetes-csomópontként működő laptopról fut."
tags = ["go", "ebitengine", "gamedev", "webassembly", "kubernetes", "grafana", "cloudflare", "self-hosting"]
categories = ["projects"]
+++

## Egy domainnel kezdődött

Szerettem volna egy partijátékot készíteni, és nagyon bírom a **hampter** mémet. Megvettem hát a **hampter.party** domaint, onnantól pedig az volt az egyetlen észszerű lépés, hogy a játékot is elkészítsem.

Az eredmény elérhető a [hampter.party](https://hampter.party/) címen. Ingyenes, és böngészőben fut számítógépen, telefonon és táblagépen is. Nem kell semmit letölteni, és fiókot sem kell létrehozni: beírsz egy nevet, és már játszhatsz is.

![Állatkák, egy lángoló grillsütő és egy óriási vörös macska a hampter.party Backyard nevű pályáján](/images/hampter-party.png)

## Kis állat, nagy harag

A hampter.party egy online platformer bunyó legfeljebb **20 játékos** számára. Tizenöt állatka közül választhatsz – a hörcsögöktől és a tengerimalacoktól a deguig és a vörös mókusig –, pontot pedig úgy szerzel, hogy a többi játékos fejére ugrasz. Mindegyik állatka ugyanazt tudja, így a választásnál kizárólag az számít, melyik a legcukibb.

Egy kör három percig tart, és néhány dolog tesz róla, hogy ne maradjon sokáig rend:

- **Hat pálya**, mindegyik a maga háztartási veszélyforrásával, például a mosókonyhát elárasztó mosógéppel vagy a hátsó kertet felgyújtó grillsütővel.
- A mennyezeti csövekből lepottyanó **bónuszok**, köztük köpködhető magok, egy lufi és egy bűzfelhő.
- **FELINE**, az óriásmacska, aki beugrik, és addig kergeti a legközelebbi állatkát, amíg a játékosok kiadós taposással távozásra nem bírják.
- **Kooperatív pillanatok**, amikor egy szobányi riválisnak néhány másodpercre össze kell fognia, és például együtt ráülnie a mosógép fedelére.

Ha senki más nincs online, botok töltik fel a szobát négy játékosig. Ha a barátaiddal játszanál, indíthatsz privát játékot, és megoszthatod velük a hatkarakteres kódját.

## Minden Go nyelven

Az egész játék **Go** nyelven íródott, kliens- és szerveroldalon egyaránt. A motorja az [Ebitengine](https://ebitengine.org/), ismertebb nevén **Ebiten**: egy Go nyelvhez készült 2D-s játékmotor.

Az Ebitengine-nel a játék **WebAssemblyre** is lefordítható, ami egy partijátéknál nagyon jól jön. A telepítés annyiból áll, hogy megnyitsz egy linket, így egy barát is másodpercek alatt csatlakozhat. Ráadásul a játék mindkét felén egyetlen nyelven, egyetlen eszközkészlettel dolgozhatok.

## Laptopból Kubernetes-csomópont

A backend nem adatközpontban fut, hanem egy **laptopon**, amely **Kubernetes**-csomópontként működik.

Kis szervernek egy laptop meglepően észszerű választás. Csendes, keveset fogyaszt, és az akkumulátora egy rövid áramszüneten is átsegítheti. A Kubernetesnek köszönhetően ugyanúgy kezelhetem, mint bármely más környezetet: leírom, minek kell futnia, a klaszter pedig gondoskodik róla, hogy fusson.

A rendszer három fő részből áll:

- **Frontend hosztolása:** Cloudflare. Kiszolgálja az oldalt és a játék WebAssembly-változatát.
- **Backend:** Go Kubernetesen, a laptopon. Működteti a játék többjátékos részét.
- **Monitorozás:** Grafana. Megmutatja, milyen állapotban van a rendszer.

A frontendet a **Cloudflare** hosztolja, így a legnagyobb letöltendő elem, vagyis maga a játék, sosem az otthoni internetkapcsolatomat terheli. A backend egy **Cloudflare Tunnelen** keresztül érhető el. Az alagút belülről nyílik meg, a hálózatomból a Cloudflare felé irányuló kimenő kapcsolatként, így a laptop nyilvános IP-cím és a routeren megnyitott port nélkül is elérhető a játékosok számára.

A monitorozásról a **Grafana** gondoskodik. Ha a szerver egy otthoni laptop, jó, ha nem kell odamennem és a ventilátorát hallgatnom ahhoz, hogy tudjam, hogyan bírja a strapát.

A kompromisszum egyértelmű: a rendszer egyetlen laptopon áll vagy bukik. Egy hörcsögökről szóló, ingyenes partijátéknál ez nekem bőven belefér.

## Hogy egy nagyobb buli is elférjen

A Go nyelvű szerver úgy készült, hogy egyetlen példányban és több példányban is futhasson. Minden játékszoba egy külön **goroutine**, amely másodpercenként 60-szor frissíti a játékot, és egy példány legfeljebb 50 szobát szolgál ki. Ha ez már nem elég, több példány is megoszthatja egymás között a munkát egy Kubernetes **StatefulSet** részeként:

- **Minden játék egyetlen podhoz tartozik.** Annak a podnak a memóriájában él, az azonosítója pedig a pod sorszámával kezdődik, így az összes többi pod tudja, hol keresse.
- **Bármelyik pod fogadhat bármelyik játékost.** Ha az alagút olyan podhoz irányít egy játékost, amely nem az ő játékát futtatja, az a pod továbbítja a WebSocket-kapcsolatot ahhoz, amelyik futtatja.
- **A podok megtalálják egymást.** A Kubernetes DNS segítségével fedezik fel a társaikat, és összefésülik a játéklistáikat, így a játékosok egyetlen közös lobbit látnak, és ehhez nincs szükség megosztott adatbázisra a háttérben.
- **A leállás kíméletes.** A leállni készülő pod nem fogad új játékokat, figyelmezteti a játékosait, és legfeljebb öt percig vár, hogy távozzanak.

Nagyobb klaszteren egy **Horizontal Pod Autoscaler** a CPU-terhelés változásának megfelelően indíthat és távolíthat el podokat. A laptopon ezt kihagyom, és egyetlen podot futtatok, mert ugyanazon a gépen a további podok nem növelnék a kapacitást. Ha a buli egyszer kinőné a laptopot, csatlakoztathatok egy újabb gépet a klaszterhez, és horizontálisan skálázhatok anélkül, hogy a játék kódján változtatnom kellene.

## Gyere, és lapíts ki valakit!

Egy mém miatt vettem egy domaint, és a végén egy valós idejű többjátékos játék lett belőle, saját infrastruktúrával és monitorozással. Egyetlen projektben találkozik a játékfejlesztés és a felhőmérnöki munka, és még egy óriásmacska is van benne.

Szedj össze néhány barátot, válassz egy állatkát, és vigyázz a macskával!

[Játssz a hampter.party oldalon](https://hampter.party/) · [Így kell játszani](https://hampter.party/how-to-play)
