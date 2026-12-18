# SkullKey: Funciones

[← Volver al README](README.es.md) · La [versión en inglés](FEATURES.md) es la más actualizada.

**Vista ampliada** — Abre SkullKey desde el menú principal de Steam o elige **Abrir vista ampliada** en su panel de acceso rápido. La barra lateral ofrece las mismas funciones que el panel.

- 🎮 **100 % modo juego** — explora, inicia sesión, instala y juega sin tocar el escritorio
- 🏪 **Cuatro tiendas, gratis** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) y **miHoYo/HoYoverse**
- ✨ **Tienda miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero y Honkai Impact 3rd, instalados desde el canal oficial *sophon* de HoYoverse: descargas por chunks en paralelo (~100 MB/s), actualizaciones que solo bajan los archivos modificados, reanudación tras reinicio, anti-cheat gestionado automáticamente (jadeite) para HI3/HSR
- 🩹 **Extras miHoYo** — actualizaciones delta (solo el diff, ~4× más pequeñas), selector de idioma de doblaje, **verificación y reparación** de integridad, y anti-trampas de Zenless Zone Zero gestionado automáticamente
- 🏛️ **Classics Reborn** — 190+ ports nativos y recompilaciones de clásicos (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), instalados desde las releases oficiales de cada proyecto, con instrucciones claras para tus archivos de juego originales (9 idiomas) — Se aplica la licencia de cada proyecto. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (mediante [Prism Launcher](https://prismlauncher.org), preconfigurado: inicia sesión con tu cuenta Microsoft y juega), Bedrock Edition (mediante [mcpelauncher](https://mcpelauncher.readthedocs.io) desde Flathub, mando nativo) y **modpacks de Modrinth** como accesos directos de Steam en un clic (búsqueda en vivo, versión fijable o actualizaciones automáticas diarias, copia automática de los mundos antes de cada cambio de versión)
- 🎯 **Battle.net y Ubisoft Connect** *(experimental)* — los clientes oficiales de Windows se ejecutan cada uno en un prefijo de Proton compartido: inicias sesión una vez, tus juegos aparecen en SkullKey, *Instalar* abre el cliente en la página del juego (una pulsación para confirmar) y *Jugar* inicia el juego directamente y cierra el cliente al salir
- 🟩 **Xbox** *(experimental)* — juegos de PC de Microsoft Store / Xbox sin Xodus Nexus: comprados, Game Pass (con suscripción) y gratuitos, con DLC y campañas, idioma de Steam, actualizaciones diarias; inicio de sesión desde el modo Juego
- 🟦 **EA** — tu biblioteca de EA con [Maxima](https://github.com/Starkka15/Maxima): inicio de sesión desde el modo Juego, instalación, juego con Proton, guardado en la nube; el idioma del juego sigue al de Steam
- 💽 **Elige el disco al instalar** — disco del sistema, microSD, discos USB o internos (con espacio libre y SSD/HDD), para Epic, GOG, Amazon, EA, miHoYo y Classics
- 💿 **Discos e instaladores** — instala juegos de Windows desde tus propias imágenes de disco (ISO, BIN/CUE…), CD/DVD/Blu-ray insertados, instaladores sin conexión (GOG…) o carpetas listas para jugar, o busca en una carpeta como Descargas: el instalador funciona en modo Juego, SkullKey encuentra el ejecutable del juego y lo añade a Steam con sus imágenes
- 👥 **Un espacio de tiendas por cuenta de Steam (multicuenta)** — cada usuario de Steam de la máquina tiene sus propios logins y bibliotecas de Epic/GOG/Amazon; cambiar de cuenta de Steam lo cambia todo automáticamente (los logins existentes quedan con la cuenta activa en el primer uso)
- 📦 **Actualización automática de juegos** — una pasada diaria en segundo plano mantiene al día todos los juegos instalados, en todas las tiendas y para todas las cuentas
- 💾 **Copia y restauración de partidas guardadas** — respalda el progreso de un juego desde su página con una acción (vía [ludusavi](https://github.com/mtkennerly/ludusavi), aprovisionado automáticamente) y restáuralo cuando quieras — juegos de Epic, GOG y Amazon, copias en `~/.local/share/skullkey-saves`
- 📺 **Multimedia y apps** — secciones extra de TV y Vídeo, Música, Juego en la nube y Apps y herramientas (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 apps seleccionadas), actualizadas automáticamente
- 🖼️ **Accesos directos de aspecto nativo** — los juegos instalados reciben automáticamente el artwork oficial de Steam (cápsula vertical, hero, logo), con la gamesdb de GOG como respaldo
- 📚 **Colecciones de Steam** — los juegos instalados se agrupan por tienda («Epic», «GOG», «Amazon») en tu biblioteca
- ⚙️ **Proton gestionado por Steam** — prefijos, ajustes por juego y límites de FPS funcionan exactamente como en los juegos de Steam
- 🔄 **Actualización automática** — las nuevas versiones se instalan silenciosamente en segundo plano (desactivable en Ajustes)
- 🌐 **9 idiomas** — la interfaz sigue automáticamente el idioma de tu consola (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Acceso rápido** — tarjetas de colores por tienda en el QAM, atajo opcional L3+R3 para abrir la tienda en cualquier lugar
- 🐧 **Compatibilidad** — trabajamos activamente para soportar todos los SO capaces de ejecutar Steam en modo juego / Big Picture (Linux por ahora): detección portable, sin suposiciones específicas de distribución Notas por distribución: [docs/OS-NOTES.md](OS-NOTES.md).

## Uso

1. Abre el menú de acceso rápido (…) → SkullKey
2. Elige una tarjeta de tienda (Epic / GOG / Amazon) e inicia sesión
3. Instala un juego: llegará a tu biblioteca de Steam con su artwork, en una colección por tienda
4. ¡A jugar!

## 📸 Capturas de pantalla

<p align="center">
  <img src="img/skullkey-epic.jpg" width="49%" alt="Epic Games library"/>
  <img src="img/skullkey-minecraft.jpg" width="49%" alt="Minecraft and modpacks"/>
</p>
<p align="center">
  <img src="img/skullkey-classics.jpg" width="49%" alt="Classics Reborn"/>
  <img src="img/skullkey-game-details.jpg" width="49%" alt="Game details"/>
</p>
<p align="center">
  <img src="img/skullkey-media.jpg" width="49%" alt="TV \& Video apps"/>
  <img src="img/skullkey-steam-game-page.jpg" width="49%" alt="Installed game in Steam"/>
</p>
