# 🗝️ SkullKey

<!-- expanded-navigation -->
**Expanded view** — Open SkullKey from the Steam main menu or choose **Open expanded view** in its Quick Access panel. The sidebar gives you access to the same features as the panel.


- 🔔 **Clickable notifications** — select a launch-options notice to open that game's Steam library page, or an update-failure notice to open SkullKey's About/update page.

> 🌐 [EN](README.md) · [FR](docs/README.fr.md) · [DE](docs/README.de.md) · [ES](docs/README.es.md) · [IT](docs/README.it.md) · [PT](docs/README.pt.md) · [NL](docs/README.nl.md) · [PL](docs/README.pl.md) · [RU](docs/README.ru.md)

**The key that opens every store.** Play your Epic Games, GOG and Amazon Games libraries directly from Game Mode on SteamOS / Bazzite — login, install, launch. No desktop mode needed.

## Features

- 🎮 **100% Game Mode** — browse, log in, install and play without ever touching the desktop
- 🏪 **Four stores, free** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) and **miHoYo/HoYoverse**
- ✨ **miHoYo store** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero and Honkai Impact 3rd, installed from HoYoverse's official *sophon* channel: parallel chunk downloads (~100 MB/s), updates that only fetch changed files, resume after reboot, anti-cheat handled automatically (jadeite) for HI3/HSR
- 🩹 **miHoYo extras** — delta updates (download only the diff, ~4× smaller), voice-over language picker, integrity **check & repair**, and Zenless Zone Zero anti-cheat handled automatically
- 🏛️ **Classics Reborn** — 180+ native ports & recompilations of classics (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), installed from each project's official releases, with clear instructions for your original game files (9 languages) — Each project’s license applies. [2026-12](docs/PORTS-DECEMBER-2026.md)

New in v1.18.0: 82 more Classics (150+ in total: Metroid Prime, Silent Hill, GoldenEye, Super Mario Sunshine, Dead Rising 2, The Legend of Dragoon…), an Update button when a new build is out, and EA games in your language.
- ⛏️ **Minecraft** — Java Edition (through [Prism Launcher](https://prismlauncher.org), pre-configured: sign in with your Microsoft account and play), Bedrock Edition (through [mcpelauncher](https://mcpelauncher.readthedocs.io) from Flathub, native controller support) and **Modrinth modpacks** as one-click Steam shortcuts (live search, version pinning or daily auto-updates, automatic world backups before every version change)
- 🎯 **Battle.net & Ubisoft Connect** *(experimental)* — the official Windows clients run in one shared Proton prefix each: log in once, your owned games appear in SkullKey, *Install* opens the client on the game's page (one press to confirm), *Play* starts the game directly and closes the client when you quit
- 🟩 **Xbox** *(experimental)* — Microsoft Store / Xbox PC games without Xodus Nexus: owned, Game Pass (while subscribed) and free-to-play games, DLC and campaigns included, Steam's language, daily updates; sign in from Game Mode
- ⚙️ **Installed games & Platforms** — see every installed game by platform (move Xbox games to another drive) and switch off the stores you don't use
- ⚠️ **Anti-cheat warning** — game pages say when an anti-cheat blocks Linux ([AreWeAntiCheatYet](https://areweanticheatyet.com))
- 🟦 **EA** — your EA library through [Maxima](https://github.com/Starkka15/Maxima): sign in from Game Mode, install, play through Proton, cloud saves; the game language follows Steam's
- 💽 **Pick the drive at install** — system drive, microSD, USB or internal drives (with free space and SSD/HDD shown), for Epic, GOG, Xbox, Amazon, EA, miHoYo and Classics
- 💿 **Discs & Installers** — install Windows games from your own disc images (ISO, BIN/CUE…), inserted CDs/DVDs/Blu-rays, offline installers (GOG…) or ready-to-play folders, or scan a folder like Downloads: the installer runs in Game Mode, SkullKey finds the game's executable and adds it to Steam with its artwork
- 👥 **One store space per Steam account (multi-account)** — every Steam user of the machine gets their own Epic/GOG/Amazon logins and library; switching the Steam account switches everything automatically (existing logins are kept by the account active at first run)
- 📦 **Games auto-update** — a daily background pass keeps every installed game current, on every store and for every account
- 💾 **Save backup & restore** — back up a game's progression from its page in one action (via [ludusavi](https://github.com/mtkennerly/ludusavi), auto-provisioned) and restore it on demand — Epic, GOG and Amazon games, backups in `~/.local/share/skullkey-saves`
- 📺 **Media & apps** — extra sections for TV & Video, Music, Cloud Gaming and Apps & Tools (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 curated apps), auto-kept up to date
- 🖼️ **Native-looking shortcuts** — installed games automatically get Steam's official artwork (vertical capsule, hero, logo), with GOG's gamesdb as fallback
- 📚 **Steam collections** — installed games are grouped per store ("Epic", "GOG", "Amazon") in your library
- ⚙️ **Proton handled by Steam** — prefixes, per-game settings and FPS limits work exactly like Steam games
- 🔄 **Auto-update** — new releases install silently in the background (can be disabled in Settings)
- 🌐 **9 languages** — the interface automatically follows your console language (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Quick access** — colored store cards in the QAM, optional L3+R3 shortcut to open the store anywhere
- 🐧 **Compatibility** — we actively work to support every OS that can run Steam in Gaming Mode / Big Picture (Linux for now): portable detection, no distro-specific assumptions Per-distro package notes: [docs/OS-NOTES.md](docs/OS-NOTES.md).

## 📸 Screenshots

<p align="center">
  <img src="docs/img/skullkey-epic.jpg" width="49%" alt="Epic Games library"/>
  <img src="docs/img/skullkey-mihoyo.jpg" width="49%" alt="miHoYo tab"/>
</p>
<p align="center">
  <img src="docs/img/skullkey-classics.jpg" width="49%" alt="Classics Reborn"/>
  <img src="docs/img/skullkey-game-details.jpg" width="49%" alt="Game details"/>
</p>
<p align="center">
  <img src="docs/img/skullkey-steam-collection.jpg" width="49%" alt="Steam collection"/>
  <img src="docs/img/skullkey-steam-game-page.jpg" width="49%" alt="Installed game in Steam"/>
</p>

## Installation

Via Decky Loader, no desktop needed:

1. Install [Decky Loader](https://decky.xyz/)
2. Enable **Developer Mode** in Decky's general settings
3. Decky settings → **Developer** → *Install plugin from URL*:
   `https://github.com/Necrosiak/SkullKey/releases/latest/download/SkullKey.zip`
   > ⚠️ Decky Loader 3.3 and newer shows a *Third-Party Plugin Installation* warning here, because the plugin is not from the Decky Store. That is expected: wait 5 seconds and confirm. It only appears once, and updates install by themselves afterwards.

Or build from source:

```bash
pnpm install && pnpm run build
sudo bash install-local.sh
```

Then open the plugin and install the store dependencies from **Settings → Dependencies**.

> **A note on automatic updates.** Decky owns the plugin's top-level directory,
> so the built-in updater can rewrite existing files but cannot create new ones.
> A release that adds a file at the top level therefore has to be installed the
> normal way — *Install plugin from URL*, above — rather than through the
> automatic update. The release notes say so whenever that is the case.

## Usage

1. Open the Quick Access Menu (…) → SkullKey
2. Pick a store card (Epic / GOG / Amazon) and log in
3. Install a game — it lands in your Steam library with proper artwork, in a per-store collection
4. Play!

## 🐛 Issues & ideas — don't hesitate!

Found a bug, a rough edge, something misbehaving on your distro? Have an idea?
**Please open an [issue](https://github.com/Necrosiak/SkullKey/issues)** —
every report directly shapes what gets built next, and no report is too small.
To help us fix it fast, include if you can:

- your distro & version (Bazzite 42, CachyOS, Ubuntu 24.04…) and how Steam runs (Gaming Mode / Big Picture / desktop)
- the plugin version (Settings → About) and the store/tab involved
- what you did, what you expected, what happened instead
- logs: `~/homebrew/logs/SkullKey/` (dependency problems: `ensure_deps.log`)

Feature requests and "it works!" reports on unusual setups are just as
valuable — they tell us what to support next.

## Credits

SkullKey is a fork of [Junk-Store](https://github.com/ebenbruyns/junkstore) by **Eben Bruyns** (BSD-3-Clause) — thanks for the solid foundations. Store engines by the [Legendary](https://github.com/derrod/legendary), [heroic-gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl) and [nile](https://github.com/imLinguin/nile) projects, and EA support by [Maxima](https://github.com/Starkka15/Maxima) (GPL-3.0, fork of [ArmchairDevelopers/Maxima](https://github.com/ArmchairDevelopers/Maxima)), rebuilt with a small language patch (source in [`maxima-patches/`](maxima-patches/)) and verified by checksum. Xbox support by the [Xodus](https://github.com/xodus-gaming) engine, as maintained in [Nexus backend](https://github.com/domsvoboda/nexus-backend) (GPL-3.0), and code adapted from [Xodus Nexus](https://github.com/domsvoboda/xodus-nexus) (MIT); the engine is built from the official source with the upstream file key-chain option (recipe in [`xodus-engine/`](xodus-engine/)) and verified by checksum. Anti-cheat data from [AreWeAntiCheatYet](https://github.com/AreWeAntiCheatYet/AreWeAntiCheatYet) (MIT).

This is an independent community project, not affiliated with Junk-Store, Valve, Epic Games, GOG or Amazon.

## License

BSD-3-Clause — see [LICENSE](LICENSE).

## AI disclaimer

AI (Claude by Anthropic and Codex by OpenAI) was used in the making of this project — for reverse engineering, development and documentation. It was **not** used for any art or creative writing. Everything released publicly is reviewed by a human, and the results are my responsibility. If that is not something you are comfortable with, now you know.

## Support development

If this project is useful to you, you can support its ongoing development on [Ko-fi](https://ko-fi.com/nekyron).

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nekyron)
