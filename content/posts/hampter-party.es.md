+++
draft = false
date = 2026-12-22T20:00:00+01:00
title = "hampter.party: un juego multijugador de peleas entre animalitos, escrito en Go y alojado en un portátil"
summary = "Me gustaba el meme del hampter, compré el dominio hampter.party y creé un party game a juego: un título multijugador gratuito de peleas entre animalitos, escrito en Go con Ebitengine y servido desde un portátil que funciona como nodo de Kubernetes."
tags = ["go", "ebitengine", "gamedev", "webassembly", "kubernetes", "grafana", "cloudflare", "self-hosting"]
categories = ["projects"]
+++

## Todo empezó con un dominio

Quería hacer un party game, y me gusta mucho el meme del **hampter**. Así que compré el dominio **hampter.party** y, después de eso, lo único sensato era hacer el juego.

El resultado ya está disponible en [hampter.party](https://hampter.party/). Es gratuito y funciona en el navegador, tanto en ordenadores como en móviles y tabletas. No hay que descargar nada ni crear ninguna cuenta: escribes un nombre y a jugar.

![Animalitos, una barbacoa en llamas y un gato naranja gigante en el mapa Backyard de hampter.party](/images/hampter-party.png)

## Pequeños animales, grandes rencores

hampter.party es un juego online de peleas y plataformas para un máximo de **20 jugadores**. Eliges uno de los 15 animalitos, desde hámsteres y cobayas hasta un degú y una ardilla roja, y consigues puntos cayendo sobre la cabeza de los demás jugadores. Todos se manejan igual, así que la única cuestión es cuál te parece más mono.

Cada ronda dura tres minutos, y hay varias cosas que se encargan de que no reine el orden:

- **Seis mapas**, cada uno con su propio peligro doméstico, como una lavadora que inunda el cuarto de la colada o una barbacoa que prende fuego al jardín.
- **Potenciadores** que caen de las tuberías del techo, entre ellos semillas para escupir, un globo y una nube apestosa.
- **FELINE**, un gato gigante que se deja caer en la partida y persigue al animalito más cercano hasta que los jugadores consiguen echarlo a base de pisotones.
- **Momentos cooperativos**, en los que una sala llena de rivales tiene que colaborar durante unos segundos, por ejemplo sentándose sobre la tapa de la lavadora.

Si no hay nadie más conectado, los bots completan la sala hasta llegar a cuatro jugadores. Para jugar con amigos, puedes crear una partida privada y compartir su código de seis caracteres.

## Todo en Go

El juego entero está escrito en **Go**, tanto el cliente como el servidor. El motor es [Ebitengine](https://ebitengine.org/), más conocido como **Ebiten**, un motor de juegos 2D para Go.

Ebitengine puede compilar un juego a **WebAssembly**, y eso le viene muy bien a un party game. Abrir un enlace es toda la instalación que hace falta, así que conseguir que un amigo se una es cuestión de segundos. Además, así puedo trabajar en las dos mitades del juego con un solo lenguaje y un único conjunto de herramientas.

## Un portátil como nodo de Kubernetes

El backend no se ejecuta en un centro de datos, sino en un **portátil** que funciona como nodo de **Kubernetes**.

Como servidor pequeño, un portátil es una opción sorprendentemente razonable. Es silencioso, consume poca energía y su batería puede mantenerlo encendido durante un corte de luz breve. Kubernetes me permite tratarlo como cualquier otro entorno: describo lo que debe estar en ejecución y el clúster se encarga de mantenerlo en marcha.

El montaje tiene tres partes principales:

- **Alojamiento del frontend:** Cloudflare. Sirve la página y el juego compilado a WebAssembly.
- **Backend:** Go sobre Kubernetes, en el portátil. Se encarga de la parte multijugador del juego.
- **Monitorización:** Grafana. Muestra el estado del sistema.

**Cloudflare** aloja el frontend, así que la descarga más grande, el propio juego, nunca tiene que pasar por la conexión de mi casa. Al backend se llega a través de un **Cloudflare Tunnel**. El túnel se abre desde dentro, como una conexión saliente desde mi red hacia Cloudflare, de modo que el portátil es accesible para los jugadores sin que necesite una dirección IP pública ni un puerto abierto en el router.

**Grafana** se ocupa de la monitorización. Cuando el servidor es un portátil que está en casa, se agradece poder ver cómo lo lleva sin tener que acercarse a escuchar el ventilador.

La contrapartida es evidente: un solo portátil es un punto único de fallo. Tratándose de un party game gratuito sobre hámsteres, lo asumo sin problema.

## Hacer sitio para una fiesta más grande

El servidor en Go está escrito para funcionar con una sola instancia o con muchas. Cada sala se ejecuta en su propia **goroutine**, que actualiza la partida 60 veces por segundo, y una instancia aloja hasta 50 salas. Cuando eso no basta, varias instancias, desplegadas como un **StatefulSet** de Kubernetes, pueden repartirse el trabajo:

- **Cada partida pertenece a un pod.** Vive en la memoria de ese pod, y su ID empieza por el número del pod, así que todos los demás pods saben dónde encontrarla.
- **Cualquier pod puede recibir a cualquier jugador.** Si el túnel lleva a un jugador hasta un pod que no aloja su partida, ese pod reenvía la conexión WebSocket al pod correcto.
- **Los pods se localizan entre sí.** Se descubren a través del DNS de Kubernetes y combinan sus listas de partidas, de modo que los jugadores ven un único lobby, sin ninguna base de datos compartida detrás.
- **El apagado es ordenado.** Un pod que está a punto de detenerse deja de aceptar partidas nuevas, avisa a sus jugadores y espera hasta cinco minutos a que se vayan.

En un clúster más grande, un **Horizontal Pod Autoscaler** puede añadir y eliminar pods según varíe la carga de CPU. En el portátil prescindo de él y ejecuto un solo pod, porque más pods en la misma máquina no aportarían capacidad adicional. Si algún día el portátil se le queda pequeño a la fiesta, puedo incorporar otra máquina al clúster y escalar horizontalmente sin cambiar el código del juego.

## Ven a espachurrar a alguien

Compré un dominio por culpa de un meme y acabé con un juego multijugador en tiempo real, su infraestructura y su monitorización. El proyecto combina el desarrollo de videojuegos con la ingeniería en la nube, y además tiene un gato gigante.

Reúne a unos cuantos amigos, elige un animalito y ten cuidado con el gato.

[Jugar a hampter.party](https://hampter.party/) · [Cómo jugar](https://hampter.party/how-to-play)
