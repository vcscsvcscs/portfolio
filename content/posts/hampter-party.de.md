+++
draft = false
date = 2026-12-22T20:00:00+01:00
title = "hampter.party: Ein Multiplayer-Brawler mit Tierchen, in Go geschrieben und auf einem Laptop gehostet"
summary = "Mir gefiel das hampter-Meme, also kaufte ich die Domain hampter.party und baute das passende Partyspiel dazu: einen kostenlosen Multiplayer-Brawler rund um kleine Tierchen, geschrieben in Go mit Ebitengine und betrieben auf einem Laptop, der als Kubernetes-Node dient."
tags = ["go", "ebitengine", "gamedev", "webassembly", "kubernetes", "grafana", "cloudflare", "self-hosting"]
categories = ["projects"]
+++

## Alles begann mit einer Domain

Ich wollte ein Partyspiel machen, und ich mag das **hampter**-Meme wirklich sehr. Also kaufte ich die Domain **hampter.party**, und danach war das einzig Vernünftige, das Spiel auch zu bauen.

Das Ergebnis ist unter [hampter.party](https://hampter.party/) online. Es ist kostenlos und läuft im Browser auf Computern, Smartphones und Tablets. Du musst nichts herunterladen und kein Konto anlegen: Du gibst einen Namen ein und spielst los.

![Tierchen, ein brennender Grill und eine riesige orangefarbene Katze auf der Karte „Backyard“ von hampter.party](/images/hampter-party.png)

## Kleine Tiere, großer Groll

hampter.party ist ein Online-Brawler im Plattformer-Stil für bis zu **20 Spieler**. Du wählst eines von 15 Tierchen aus, von Hamstern und Meerschweinchen bis hin zu einem Degu und einem roten Eichhörnchen, und sammelst Punkte, indem du anderen Spielern auf dem Kopf landest. Die Tierchen spielen sich alle gleich, bei der Wahl geht es also nur darum, welches das niedlichste ist.

Eine Runde dauert drei Minuten, und ein paar Dinge sorgen dafür, dass es dabei nicht lange ordentlich bleibt:

- **Sechs Karten**, jede mit ihrer eigenen häuslichen Gefahrenquelle, etwa einer Waschmaschine, die die Waschküche unter Wasser setzt, oder einem Grill, der den Garten in Brand steckt.
- **Power-ups**, die aus den Rohren an der Decke fallen, darunter Kerne zum Spucken, ein Luftballon und eine Stinkwolke.
- **FELINE**, eine riesige Katze, die hereinplatzt, stets das nächstgelegene Tierchen jagt und erst das Weite sucht, wenn die Spieler lange genug auf ihr herumgetrampelt sind.
- **Koop-Momente**, in denen ein Raum voller Rivalen für ein paar Sekunden zusammenarbeiten muss, zum Beispiel indem man sich gemeinsam auf den Deckel der Waschmaschine setzt.

Wenn sonst niemand online ist, füllen Bots den Raum auf, bis vier Spieler zusammen sind. Für eine Runde unter Freunden kannst du ein privates Spiel starten und den sechsstelligen Code teilen.

## Alles in Go

Das gesamte Spiel ist in **Go** geschrieben, auf dem Client ebenso wie auf dem Server. Als Engine dient [Ebitengine](https://ebitengine.org/), besser bekannt als **Ebiten**, eine 2D-Game-Engine für Go.

Ebitengine kann ein Spiel nach **WebAssembly** kompilieren, und das passt hervorragend zu einem Partyspiel. Die gesamte Installation besteht darin, einen Link zu öffnen, sodass es nur Sekunden dauert, bis ein Freund mitspielt. Außerdem kann ich so an beiden Hälften des Spiels in einer einzigen Sprache und mit denselben Werkzeugen arbeiten.

## Ein Laptop als Kubernetes-Node

Das Backend läuft nicht in einem Rechenzentrum. Es läuft auf einem **Laptop**, der als **Kubernetes**-Node dient.

Ein Laptop gibt einen überraschend brauchbaren kleinen Server ab. Er ist leise, verbraucht wenig Strom, und sein Akku kann einen kurzen Stromausfall überbrücken. Dank Kubernetes kann ich ihn wie jede andere Umgebung behandeln: Ich beschreibe, was laufen soll, und der Cluster hält es am Laufen.

Das Setup besteht aus drei Hauptteilen:

- **Frontend-Hosting:** Cloudflare. Liefert die Seite und den WebAssembly-Build des Spiels aus.
- **Backend:** Go auf Kubernetes, auf dem Laptop. Übernimmt den Multiplayer-Teil des Spiels.
- **Monitoring:** Grafana. Zeigt, wie es dem System geht.

**Cloudflare** hostet das Frontend, sodass der größte Download, nämlich das Spiel selbst, nie über meinen Heimanschluss laufen muss. Das Backend ist über einen **Cloudflare Tunnel** angebunden. Der Tunnel wird von innen aufgebaut, als ausgehende Verbindung von meinem Netzwerk zu Cloudflare. So ist der Laptop für die Spieler erreichbar, ohne dass er eine öffentliche IP-Adresse oder einen offenen Port am Router braucht.

**Grafana** übernimmt das Monitoring. Wenn als Server ein Laptop zu Hause dient, ist es gut zu sehen, wie er sich schlägt, ohne erst hinübergehen und auf den Lüfter horchen zu müssen.

Der Nachteil liegt auf der Hand: Ein einzelner Laptop ist ein Single Point of Failure. Bei einem kostenlosen Partyspiel rund um Hamster kann ich damit gut leben.

## Komm und mach jemanden platt

Ich habe wegen eines Memes eine Domain gekauft, und am Ende ist daraus ein Echtzeit-Multiplayer-Spiel samt Infrastruktur und Monitoring geworden. Es vereint Spieleentwicklung und Cloud-Engineering in einem Projekt, und eine riesige Katze kommt auch darin vor.

Schnapp dir ein paar Freunde, such dir ein Tierchen aus und nimm dich vor der Katze in Acht.

[hampter.party spielen](https://hampter.party/) · [So wird gespielt](https://hampter.party/how-to-play)
