# SkullKey: Fonctionnalités

[← Retour au README](README.fr.md) · La [version anglaise](FEATURES.md) est la plus à jour.

**Vue étendue** — Ouvrez SkullKey depuis le menu principal Steam ou choisissez **Ouvrir la vue étendue** dans son panneau d’accès rapide. La barre latérale donne accès aux mêmes fonctions que le panneau.

- 🎮 **100% mode jeu** — parcourir, se connecter, installer et jouer sans toucher au bureau
- 🏪 **Quatre boutiques, gratuites** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) et **miHoYo/HoYoverse**
- ✨ **Boutique miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero et Honkai Impact 3rd, installés depuis le canal officiel *sophon* de HoYoverse : téléchargement par chunks en parallèle (~100 Mo/s), mises à jour qui ne prennent que les fichiers modifiés, reprise après redémarrage, anti-cheat géré automatiquement (jadeite) pour HI3/HSR
- 🩹 **Extras miHoYo** — mises à jour delta (ne télécharge que le diff, ~4× plus léger), sélecteur de langue de doublage, **vérification & réparation** d'intégrité, et anti-cheat de Zenless Zone Zero géré automatiquement
- 🏛️ **Classics Reborn** — 190+ ports natifs et recompilations de classiques (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), installés depuis les releases officielles de chaque projet, avec des instructions claires pour vos fichiers de jeu originaux (9 langues) — La licence propre à chaque projet s’applique. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (via [Prism Launcher](https://prismlauncher.org), pré-configuré : connectez votre compte Microsoft et jouez), Bedrock Edition (via [mcpelauncher](https://mcpelauncher.readthedocs.io) depuis Flathub, manette native) et **modpacks Modrinth** en raccourcis Steam un clic (recherche live, version épinglable ou màj auto quotidiennes, backup automatique des mondes avant chaque changement de version)
- 🎯 **Battle.net & Ubisoft Connect** *(expérimental)* — les clients Windows officiels tournent chacun dans un préfixe Proton partagé : une seule connexion, tes jeux possédés apparaissent dans SkullKey, *Installer* ouvre le client sur la page du jeu (un appui pour valider), *Jouer* lance directement le jeu et ferme le client quand tu quittes
- 🟩 **Xbox** *(expérimental)* — jeux PC du Microsoft Store / Xbox sans Xodus Nexus : possédés, Game Pass (pendant l'abonnement) et gratuits, DLC et campagnes compris, langue de Steam, mises à jour quotidiennes ; connexion depuis le mode Jeu
- 🟦 **EA** — votre bibliothèque EA via [Maxima](https://github.com/Starkka15/Maxima) : connexion depuis le mode Jeu, installation, lancement via Proton, sauvegardes cloud ; la langue du jeu suit celle de Steam
- 💽 **Choix du disque à l'installation** — disque système, microSD, disques USB ou internes (espace libre et SSD/HDD affichés), pour Epic, GOG, Amazon, EA, miHoYo et les Classiques
- 💿 **Disques & installeurs** — installez des jeux Windows depuis vos propres images disque (ISO, BIN/CUE…), CD/DVD/Blu-ray insérés, installeurs hors ligne (GOG…) ou dossiers prêts à jouer, ou scannez un dossier comme Téléchargements : l'installeur tourne en mode Jeu, SkullKey trouve l'exécutable du jeu et l'ajoute à Steam avec ses images
- 👥 **Un espace boutiques par compte Steam (multi-comptes)** — chaque utilisateur Steam de la machine a ses propres logins et bibliothèques Epic/GOG/Amazon ; changer de compte Steam bascule tout automatiquement (les logins existants restent au compte actif à la première utilisation)
- 📦 **Mise à jour auto des jeux** — un passage quotidien en arrière-plan garde tous les jeux installés à jour, sur toutes les boutiques et pour tous les comptes
- 💾 **Sauvegarde & restauration des saves** — sauvegarde la progression d'un jeu depuis sa page en une action (via [ludusavi](https://github.com/mtkennerly/ludusavi), auto-provisionné) et restaure-la à la demande — jeux Epic, GOG et Amazon, backups dans `~/.local/share/skullkey-saves`
- 📺 **Médias & applis** — des sections en plus pour TV & Vidéo, Musique, Jeu cloud et Applis & outils (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 applis triées), tenues à jour automatiquement
- 🖼️ **Raccourcis d'aspect natif** — les jeux installés reçoivent automatiquement l'artwork officiel Steam (jaquette verticale, bandeau, logo), avec la gamesdb de GOG en secours
- 📚 **Collections Steam** — les jeux installés sont regroupés par boutique (« Epic », « GOG », « Amazon ») dans votre bibliothèque
- ⚙️ **Proton géré par Steam** — préfixes, réglages par jeu et limite de FPS fonctionnent exactement comme pour les jeux Steam
- 🔄 **Mise à jour automatique** — les nouvelles versions s'installent silencieusement en arrière-plan (désactivable dans les Réglages)
- 🌐 **9 langues** — l'interface suit automatiquement la langue de votre console (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Accès rapide** — cartes colorées par boutique dans le QAM, raccourci L3+R3 optionnel pour ouvrir la boutique n'importe où
- 🐧 **Compatibilité** — nous faisons le nécessaire pour prendre en charge tous les OS capables de faire tourner Steam en mode jeu / Big Picture (Linux pour le moment) : détection portable, aucune supposition propre à une distribution Notes par distribution : [docs/OS-NOTES.md](OS-NOTES.md).

## Utilisation

1. Ouvrez le menu d'accès rapide (…) → SkullKey
2. Choisissez une carte boutique (Epic / GOG / Amazon) et connectez-vous
3. Installez un jeu — il arrive dans votre bibliothèque Steam avec son artwork, dans une collection par boutique
4. Jouez !

## 📸 Captures d'écran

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
