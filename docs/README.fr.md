# 🗝️ SkullKey

<!-- expanded-navigation -->
**Vue étendue** — Ouvrez SkullKey depuis le menu principal Steam ou choisissez **Ouvrir la vue étendue** dans son panneau d’accès rapide. La barre latérale donne accès aux mêmes fonctions que le panneau.


**Nouveau en v1.15.1 :** les notifications d’options de lancement ouvrent la page du jeu dans la bibliothèque Steam ; les erreurs de mise à jour ouvrent la page À propos / Mise à jour de SkullKey.

> 🌐 [EN](../README.md) · [FR](README.fr.md) · [DE](README.de.md) · [ES](README.es.md) · [IT](README.it.md) · [PT](README.pt.md) · [NL](README.nl.md) · [PL](README.pl.md) · [RU](README.ru.md)

**La clé qui ouvre toutes les boutiques.** Jouez à vos bibliothèques Epic Games, GOG et Amazon Games directement depuis le mode jeu sur SteamOS / Bazzite — connexion, installation, lancement. Sans jamais passer par le mode bureau.

## Fonctionnalités

- 🎮 **100% mode jeu** — parcourir, se connecter, installer et jouer sans toucher au bureau
- 🏪 **Quatre boutiques, gratuites** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) et **miHoYo/HoYoverse**
- ✨ **Boutique miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero et Honkai Impact 3rd, installés depuis le canal officiel *sophon* de HoYoverse : téléchargement par chunks en parallèle (~100 Mo/s), mises à jour qui ne prennent que les fichiers modifiés, reprise après redémarrage, anti-cheat géré automatiquement (jadeite) pour HI3/HSR
- 🩹 **Extras miHoYo** — mises à jour delta (ne télécharge que le diff, ~4× plus léger), sélecteur de langue de doublage, **vérification & réparation** d'intégrité, et anti-cheat de Zenless Zone Zero géré automatiquement
- 🏛️ **Classics Reborn** — 180+ ports natifs et recompilations de classiques (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), installés depuis les releases officielles de chaque projet, avec des instructions claires pour vos fichiers de jeu originaux (9 langues) — La licence propre à chaque projet s’applique. [2026-12](PORTS-DECEMBER-2026.md)

Nouveau en v1.18.0 : 82 Classiques de plus (plus de 150 au total : Metroid Prime, Silent Hill, GoldenEye, Super Mario Sunshine, Dead Rising 2, The Legend of Dragoon…), un bouton Mettre à jour quand une nouvelle version sort, et les jeux EA dans votre langue.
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

## 📸 Captures d'écran

<p align="center">
  <img src="img/skullkey-epic.jpg" width="49%" alt="Epic Games library"/>
  <img src="img/skullkey-mihoyo.jpg" width="49%" alt="miHoYo tab"/>
</p>
<p align="center">
  <img src="img/skullkey-classics.jpg" width="49%" alt="Classics Reborn"/>
  <img src="img/skullkey-game-details.jpg" width="49%" alt="Game details"/>
</p>
<p align="center">
  <img src="img/skullkey-steam-collection.jpg" width="49%" alt="Steam collection"/>
  <img src="img/skullkey-steam-game-page.jpg" width="49%" alt="Installed game in Steam"/>
</p>

## Installation

Via Decky Loader, sans passer par le bureau :

1. Installez [Decky Loader](https://decky.xyz/)
2. Activez le **mode développeur** dans les réglages généraux de Decky
3. Réglages Decky → **Développeur** → *Installer un plugin depuis une URL* :
   `https://github.com/Necrosiak/SkullKey/releases/latest/download/SkullKey.zip`
   > ⚠️ Decky Loader 3.3 et plus récent affiche ici un avertissement *Installation d'un plugin tiers*, car le plugin ne vient pas du Decky Store. C'est normal : attendez 5 secondes et confirmez. Il n'apparaît qu'une fois, et les mises à jour s'installent ensuite toutes seules.

Ou compilez depuis les sources :

```bash
pnpm install && pnpm run build
sudo bash install-local.sh
```

Ouvrez ensuite le plugin et installez les dépendances des boutiques depuis **Réglages → Dépendances**.

## Utilisation

1. Ouvrez le menu d'accès rapide (…) → SkullKey
2. Choisissez une carte boutique (Epic / GOG / Amazon) et connectez-vous
3. Installez un jeu — il arrive dans votre bibliothèque Steam avec son artwork, dans une collection par boutique
4. Jouez !

## 🐛 Issues et idées — n'hésitez pas !

Un bug, un truc qui accroche, un comportement bizarre sur votre distribution ?
Une idée ? **Ouvrez une [issue](https://github.com/Necrosiak/SkullKey/issues)**
— chaque retour oriente directement la suite du développement, et aucun
signalement n'est trop petit. Pour nous aider à corriger vite, indiquez si
possible :

- votre distribution et sa version (Bazzite 42, CachyOS, Ubuntu 24.04…) et comment Steam tourne (mode jeu / Big Picture / bureau)
- la version du plugin (Réglages → À propos) et la boutique/l'onglet concerné
- ce que vous avez fait, ce que vous attendiez, ce qui s'est passé à la place
- les logs : `~/homebrew/logs/SkullKey/` (problèmes de dépendances : `ensure_deps.log`)

Les demandes de fonctionnalités et les retours « ça marche ! » sur des configs
inhabituelles sont tout aussi précieux — ils nous disent quoi supporter ensuite.

## Crédits

SkullKey est un fork de [Junk-Store](https://github.com/ebenbruyns/junkstore) d'**Eben Bruyns** (BSD-3-Clause) — merci pour les solides fondations. Moteurs de boutiques : [Legendary](https://github.com/derrod/legendary), [heroic-gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl) et [nile](https://github.com/imLinguin/nile). EA : [Maxima](https://github.com/Starkka15/Maxima) (GPL-3.0, fork de [ArmchairDevelopers/Maxima](https://github.com/ArmchairDevelopers/Maxima)).

Projet communautaire indépendant, non affilié à Junk-Store, Valve, Epic Games, GOG ni Amazon.

## Licence

BSD-3-Clause — voir [LICENSE](../LICENSE).

## Mention IA

L'IA (Claude d'Anthropic et Codex d'OpenAI) a été utilisée dans la réalisation de ce projet — pour la rétro-ingénierie, le développement et la documentation. Elle n'a **pas** servi pour de l'art ni de l'écriture créative. Tout ce qui est publié est relu par un humain, et le résultat reste sous ma responsabilité. Si cela vous dérange, vous voilà informé.

## Soutenir le développement

Si ce projet vous est utile, vous pouvez soutenir son développement continu sur [Ko-fi](https://ko-fi.com/nekyron).

[![Soutenez-moi sur Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nekyron)
