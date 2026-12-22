+++
draft = false
date = 2026-12-22T20:00:00+01:00
title = "hampter.party: A Multiplayer Critter Brawler in Go, Hosted on a Laptop"
summary = "I liked the hampter meme, bought the domain hampter.party, and built a party game to go with it: a free multiplayer brawler about small critters, written in Go with Ebitengine and served from a laptop running as a Kubernetes node."
tags = ["go", "ebitengine", "gamedev", "webassembly", "kubernetes", "grafana", "cloudflare", "self-hosting"]
categories = ["projects"]
+++

## It started with a domain

I wanted to make a party game, and I really like the **hampter** meme. So I bought the domain **hampter.party**, and after that the only sensible thing to do was to make the game.

The result is live at [hampter.party](https://hampter.party/). It is free and runs in the browser on computers, phones and tablets. There is nothing to download and no account to create: you type a name and play.

![Critters, a burning grill and a giant orange cat in the Backyard map of hampter.party](/images/hampter-party.png)

## Small animals, big grudges

hampter.party is an online platform brawler for up to **20 players**. You pick one of 15 critters, from hamsters and guinea pigs to a degu and a red squirrel, and score points by landing on other players' heads. They all play the same, so the choice is purely about which one is the cutest.

A round lasts three minutes, and a few things keep it from staying tidy:

- **Six maps**, each with its own household hazard, such as a washing machine that floods the laundry room or a grill that sets the backyard on fire.
- **Power-ups** that drop from the ceiling pipes, including seeds to spit, a balloon and a stink cloud.
- **FELINE**, a giant cat that drops in and chases the nearest critter until the players stomp it into leaving.
- **Co-op moments**, when a room full of rivals has to work together for a few seconds, for example by sitting on the lid of the washing machine.

If nobody else is online, bots fill the room up to four players. For a round with friends, you can start a private game and share its six-character code.

## Everything in Go

The whole game is written in **Go**, on the client as well as on the server. The engine is [Ebitengine](https://ebitengine.org/), better known as **Ebiten**, a 2D game engine for Go.

Ebitengine can compile a game to **WebAssembly**, and that suits a party game very well. Opening a link is the entire installation, so getting a friend to join takes seconds. It also means that I can work on both halves of the game in one language, with one set of tools.

## A laptop as a Kubernetes node

The backend does not run in a data centre. It runs on a **laptop** that serves as a **Kubernetes** node.

A laptop is a surprisingly reasonable small server. It is quiet, it uses little power, and its battery can carry it through a short power cut. Kubernetes lets me treat it like any other environment: I describe what should be running, and the cluster keeps it running.

The setup has three main parts:

- **Frontend hosting:** Cloudflare. Serves the page and the WebAssembly build of the game.
- **Backend:** Go on Kubernetes, on the laptop. Runs the multiplayer side of the game.
- **Monitoring:** Grafana. Shows how the system is doing.

**Cloudflare** hosts the frontend, so the largest download, the game itself, never has to come from my home connection. The backend is reached through a **Cloudflare Tunnel**. The tunnel is opened from the inside, as an outgoing connection from my network to Cloudflare, so the laptop is reachable for players without a public IP address or an open port on the router.

**Grafana** covers the monitoring. When a server is a laptop at home, it is good to see how it is coping without having to walk over and listen to the fan.

The trade-off is clear: a single laptop is a single point of failure. For a free party game about hamsters, I am comfortable with that.

## Making room for a bigger party

The Go server is written to run as one instance or as many. Every game room is its own **goroutine**, which updates the game 60 times a second, and one instance hosts up to 50 rooms. When that is not enough, several instances can share the work as a Kubernetes **StatefulSet**:

- **Each game belongs to one pod.** It lives in that pod's memory, and its ID starts with the pod's number, so every other pod knows where to find it.
- **Any pod can take any player.** If the tunnel hands a player to a pod that does not host their game, that pod relays the WebSocket connection to the one that does.
- **The pods find each other.** They discover their peers through Kubernetes DNS and merge their game lists, so players see a single lobby, with no shared database behind it.
- **Shutdowns are gentle.** A pod that is about to stop accepts no new games, warns its players and waits up to five minutes for them to leave.

On a larger cluster, a **Horizontal Pod Autoscaler** can add and remove pods as the CPU load changes. On the laptop I leave it out and run a single pod, because extra pods on the same machine would not add any capacity. If the party ever outgrows the laptop, I can join another machine to the cluster and scale out without changing the game's code.

## Come and squish someone

I bought a domain because of a meme and ended up with a real-time multiplayer game, its infrastructure and its monitoring. It brings game development and cloud engineering together in one project, and it has a giant cat in it.

Grab a few friends, pick a critter, and mind the cat.

[Play hampter.party](https://hampter.party/) · [How to play](https://hampter.party/how-to-play)
