# SkullKey: Functies

[← Terug naar de README](README.nl.md) · De [Engelse versie](FEATURES.md) is het meest actueel.

**Uitgebreide weergave** — Open SkullKey via het Steam-hoofdmenu of kies **Uitgebreide weergave openen** in het sneltoegangspaneel. De zijbalk biedt dezelfde functies als het paneel.

- 🎮 **100% gamemodus** — bladeren, inloggen, installeren en spelen zonder de desktop aan te raken
- 🏪 **Vier winkels, gratis** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) en **miHoYo/HoYoverse**
- ✨ **miHoYo-winkel** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero en Honkai Impact 3rd, geïnstalleerd via HoYoverses officiële *sophon*-kanaal: parallelle chunk-downloads (~100 MB/s), updates die alleen gewijzigde bestanden ophalen, hervatten na herstart, anti-cheat automatisch geregeld (jadeite) voor HI3/HSR
- 🩹 **miHoYo-extra's** — delta-updates (alleen het verschil, ~4× kleiner), keuzemenu voor de stemtaal, integriteits**controle & reparatie**, en Zenless Zone Zero-anti-cheat automatisch afgehandeld
- 🏛️ **Classics Reborn** — 190+ native ports & hercompilaties van klassiekers (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), geïnstalleerd vanaf de officiële releases van elk project, met duidelijke instructies voor je originele spelbestanden (9 talen) — De licentie van elk project is van toepassing. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (via [Prism Launcher](https://prismlauncher.org), voorgeconfigureerd: log in met je Microsoft-account en speel), Bedrock Edition (via [mcpelauncher](https://mcpelauncher.readthedocs.io) van Flathub, native controllerondersteuning) en **Modrinth-modpacks** als één-klik-Steam-snelkoppelingen (live zoeken, versie vastzetten of dagelijkse auto-updates, automatische wereldenback-ups vóór elke versiewissel)
- 🎯 **Battle.net & Ubisoft Connect** *(experimenteel)* — de officiële Windows-clients draaien elk in één gedeelde Proton-prefix: één keer inloggen, je games verschijnen in SkullKey, *Installeren* opent de client op de pagina van de game (één druk om te bevestigen), *Spelen* start de game direct en sluit de client wanneer je stopt
- 🟩 **Xbox** *(experimenteel)* — Microsoft Store-/Xbox-pc-games zonder Xodus Nexus: gekochte, Game Pass (met abonnement) en gratis games, inclusief DLC en campagnes, Steam-taal, dagelijkse updates; inloggen vanuit de gamemodus
- 🟦 **EA** — je EA-bibliotheek via [Maxima](https://github.com/Starkka15/Maxima): inloggen vanuit de Gamemodus, installeren, spelen via Proton, cloudsaves; de speltaal volgt die van Steam
- 💽 **Kies de schijf bij installatie** — systeemschijf, microSD, USB- of interne schijven (met vrije ruimte en SSD/HDD), voor Epic, GOG, Amazon, EA, miHoYo en Classics
- 💿 **Schijven & installers** — installeer Windows-games vanaf je eigen schijfkopieën (ISO, BIN/CUE…), geplaatste cd's/dvd's/Blu-rays, offline-installers (GOG…) of speelklare mappen, of doorzoek een map zoals Downloads: de installer draait in Gamemodus, SkullKey vindt het uitvoerbare bestand en zet het met afbeeldingen in Steam
- 👥 **Eén winkelruimte per Steam-account (multi-account)** — elke Steam-gebruiker van de machine heeft eigen Epic/GOG/Amazon-logins en bibliotheken; wisselen van Steam-account schakelt alles automatisch om (bestaande logins blijven bij het account dat bij het eerste gebruik actief is)
- 📦 **Auto-update van games** — een dagelijkse achtergrondronde houdt alle geïnstalleerde games actueel, in elke winkel en voor elk account
- 💾 **Back-up & herstel van saves** — maak met één actie vanaf de spelpagina een back-up van de voortgang (via [ludusavi](https://github.com/mtkennerly/ludusavi), automatisch voorzien) en herstel die op verzoek — Epic-, GOG- en Amazon-games, back-ups in `~/.local/share/skullkey-saves`
- 📺 **Media & apps** — extra secties voor Tv & video, Muziek, Cloudgaming en Apps & tools (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 geselecteerde apps), automatisch up-to-date gehouden
- 🖼️ **Native ogende snelkoppelingen** — geïnstalleerde games krijgen automatisch Steams officiële artwork (verticale capsule, hero, logo), met GOGs gamesdb als terugval
- 📚 **Steam-collecties** — geïnstalleerde games worden per winkel („Epic", „GOG", „Amazon") gegroepeerd in je bibliotheek
- ⚙️ **Proton beheerd door Steam** — prefixes, instellingen per game en FPS-limieten werken precies zoals bij Steam-games
- 🔄 **Auto-update** — nieuwe versies installeren zichzelf stil op de achtergrond (uit te schakelen in Instellingen)
- 🌐 **9 talen** — de interface volgt automatisch de taal van je console (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Snelle toegang** — gekleurde winkelkaarten in het QAM, optionele L3+R3-sneltoets om de winkel overal te openen
- 🐧 **Compatibiliteit** — we werken er actief aan om elk OS te ondersteunen dat Steam in gamemodus / Big Picture kan draaien (voorlopig Linux): portable detectie, geen distributiespecifieke aannames Notities per distributie: [docs/OS-NOTES.md](OS-NOTES.md).

## Gebruik

1. Open het snelmenu (…) → SkullKey
2. Kies een winkelkaart (Epic / GOG / Amazon) en log in
3. Installeer een game — hij verschijnt in je Steam-bibliotheek met artwork, in een collectie per winkel
4. Spelen!

## 📸 Screenshots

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
