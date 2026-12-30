# Changelog

## 1.26.0 — 2026-12-30

### New

- **Save logs to Downloads**, in Settings → Logs: one text file to attach when you report a problem. Links, keys, addresses and the names of your Steam and saved store accounts are removed. Please still check it before sharing ([#18](https://github.com/Necrosiak/SkullKey/issues/18)).

### Privacy

- **Account names stay out of the log.** When you switched between two accounts of a store, their names could be written to SkullKey's log, on your device only.

Suggested by [@numeraltrace](https://github.com/numeraltrace). Thank you!

Validation: all tests pass, with new ones for the saved file. On a BC-250, the button was used in Game Mode with real logs, and none of the account names known on that machine was left in the file. Not tested: SteamOS.

## 1.25.0 — 2026-12-30

### Changed

- **Everything opens in one place** ([#18](https://github.com/Necrosiak/SkullKey/issues/18)). The stores, the downloads and the settings now open in the expanded view, wherever you start from: the quick menu, the download icon in the top bar or a notification. The separate full-screen pages are gone.
- **A line separates the stores from the settings** in the menu of that view, which now opens on the line you picked.

### Fixes

- **Pages no longer open behind the window.** The download button of a store opened its page behind the expanded view, and so did links, "go to the Steam page" and the sign-in pages. The download button now switches to Downloads. For the others, SkullKey closes its window first, and it comes back after you have signed in.

### Security

- **Every archive is counted before it is unpacked** ([#17](https://github.com/Necrosiak/SkullKey/issues/17)). The limits of 1.24.1 only worked for archives that `7z` can read. The `7z` of Bazzite cannot read rar, contrary to what we wrote, so a rar was unpacked without them. `unrar`, `unar` and `bsdtar` now have the same limits, and an archive that none of them can count is refused. In the catalog, only Sly Cooper comes as a rar.

Both reported by [@numeraltrace](https://github.com/numeraltrace). Thank you!

Validation: all tests pass, with new ones for these cases. On a BC-250: a real rar was counted by `unrar` and `unar`, unpacked, and refused above the limit. The quick menu, the download button and the way back after signing in were tried in Game Mode, with a simulated sign-in. Not tested: a real sign-in with this version, a web page opened from SkullKey, a full install of Sly Cooper, `bsdtar` with a rar, SteamOS.

## 1.24.2 — 2026-12-29

### Changed

- **Jadeite can be updated again without a new SkullKey.** Since 1.24.1, the helper that starts Honkai Impact 3rd and Honkai: Star Rail was a fixed version. SkullKey now also reads which version we have checked from our repository, and updates Jadeite by itself when it changes. The file must still match the SHA-256 we recorded. If the repository cannot be reached, the installed version stays.
- **We are told when a new Jadeite comes out.** A weekly check opens an issue here. It never changes the version on its own.

Today's version, 5.0.1, is still the latest, so nothing changes for your games.

Validation: all tests pass, with new ones for these cases, and the real Jadeite file was downloaded and unpacked with this code. Not tested: a real move to a newer version, since there is none yet, and a miHoYo game.

## 1.24.1 — 2026-12-29

A second round of security fixes, after another review by [@numeraltrace](https://github.com/numeraltrace) ([#17](https://github.com/Necrosiak/SkullKey/issues/17)). Nothing shows that any of this was ever used against anyone.

### Security

- **An old downloader is gone.** SkullKey still had a function that could download any address, without checking the certificate, and unpack it in its data folder. Nothing in the interface used it.
- **The helpers for miHoYo games are checked.** Jadeite is now a fixed version with a SHA-256 checksum, unpacked in a temporary folder first. An older copy stays in place if the download fails. The tool that applies game updates (hpatchz) is checked the same way.
- **Archives have limits.** Ports, Xbox components and Jadeite are refused if they hold far too many files, or more than the disk can take. Links that lead outside their folder are refused too, now also for Xbox components.
- **The key of the local port is no longer in its address.** It is sent in the first message.
- **Releases have a build attestation.** `gh attestation verify SkullKey.zip --repo Necrosiak/SkullKey` shows that the file was built by this repository.

Validation: all tests pass, with new ones for these cases. On a BC-250, with real downloads: Jadeite, hpatchz, the Xbox engine and three ports (zip, tar.gz and 7z) were unpacked with this code, and the local port was tried with good and bad keys. Every file and link of the installed Xbox runtime passes the stricter check. Not tested: a full install of the Xbox runtime, a miHoYo game, SteamOS. Archives that only `unrar`, `unar` or `bsdtar` can open are not counted before they are unpacked.

## 1.24.0 — 2026-12-28

### Fixes

- **New Linux apps and ports start again.** Since the Steam client of 21 December, an app installed from SkullKey could stop at once with "compatibility tool failed", or be run through Proton by mistake. SkullKey asked Steam to clear the compatibility tool, and Steam now takes that badly. It no longer asks. If an app installed since then does not start, uninstall it and install it again.
- **A Proton version is always chosen for Windows games.** The list SkullKey used to read is gone from Steam. If you never picked a default Proton, it now uses Steam's own default.

### New

- **Three more apps in Apps & tools**, suggested by [@numeraltrace](https://github.com/numeraltrace) ([#16](https://github.com/Necrosiak/SkullKey/issues/16)): **ProtonPlus** (Proton-GE and other compatibility tools), **LocalSend** (send files to your phone or PC over your own network) and **FSearch** (find files by name). They come from Flathub. They are desktop tools: the controller does not move around in them unless you use a mouse-style Steam layout.
- **Private security reports.** `SECURITY.md` now links to GitHub's private form.

Validation: all tests pass, with a new one for the compatibility tool. On a BC-250 in Game Mode, the failure was reproduced, then the three apps were started from Steam with this version: a new install, and two shortcuts that were replaced. Not tested: a file transfer with LocalSend, a new port installed through the download queue, a Windows game on a system without a default Proton, SteamOS.

## 1.23.2 — 2026-12-28

A security release, after the review by [@numeraltrace](https://github.com/numeraltrace) ([#17](https://github.com/Necrosiak/SkullKey/issues/17)). Nothing shows that any of this was ever used against anyone.

### Security

- **A web page can no longer reach SkullKey.** The page that installs the store tools uses a local port that accepted any connection. A web page open on the same machine could have installed or removed those tools. It now only accepts Steam's interface, with a key that changes at every start.
- **Sign-in codes stay out of the log.** The code received from Epic or Amazon was written to SkullKey's log. These codes work once and for a short time, but look at an old log before you share it.
- **Text from the stores can no longer run code in Steam.** Game descriptions and error details keep their simple formatting, and everything else is dropped.
- **Proton builds are unpacked safely.** An archive can no longer write outside its folder, and a failed install leaves nothing behind.
- **Updates only come from this repository**, and are checked against the SHA-256 published by GitHub.
- **Fixed versions for the Epic and Amazon tools**, with a checksum for every Python package. The build tools are fixed too, and the release no longer contains Python cache files.

### Fixes

- **The Amazon tools install again.** Since the end of October, the latest code of nile misses one of its own files and does not start. SkullKey now installs nile 1.2.0, and repairs a broken install at the next start.

Validation: all tests pass, with new ones for each point. On a BC-250 in Game Mode, the local port answers Steam's interface and refuses another website or a missing key, and hostile HTML ran nothing in Steam's interface. A full GE-Proton build was packed again, then unpacked with the new code: the result is identical. The Epic and Amazon tools were installed from scratch on Bazzite and CachyOS, and a broken Amazon install was repaired. Not tested: a new sign-in to a store, an install from the dependencies page, SteamOS, Python 3.10.

## 1.23.1 — 2026-12-19

### Fixes

- **No more false failure message after an automatic update.** SkullKey asked you to install the update by hand when it was already installed. It now says that the update becomes active the next time Steam starts. 1.23.0 may still show the old message once, when it installs this version.
- On a slow connection at startup, SkullKey waits long enough to tell you the result of the update.
- An automatic update never asks to restart the whole Decky Loader any more, which would stop the other plugins.

Validation: all tests pass, including new ones for the automatic update. The message was checked on a BC-250 with a simulated update.

## 1.23.0 — 2026-12-19

### New

- **The expanded view shares its frame with Steamcord and BoneCast**: same sidebar, spacing and buttons. Each store keeps its own color ([Steamcord #146](https://github.com/Necrosiak/Steamcord/issues/146)).

### Fixes

- **Up and down keep your column.** Moving from one row of buttons to another could go back to the last button used in that row. This covers the store toolbar, the sign-in card, the Xbox filters, the settings, the free games and the dependencies.
- **No more black rectangle while a store loads.** Steam changed the internal name our style relied on.
- **The icon buttons of a store have a name** for screen readers: actions, downloads, configuration and store.

Validation: all tests pass, including a new one for the rows. On a BC-250 in Game Mode, the quick menu and the expanded view were measured in the nine languages, also at the size of a Steam Deck screen: nothing leaves the window. The columns were checked with Steam's own navigation, driven by a script. Installing and starting games did not change and was not tested again. Not tested: a real Steam Deck, a real controller on the new frame, a screen reader.

## 1.22.2 — 2026-12-18

### Fixes

- **Battle.net and Ubisoft sign-in works again on stock SteamOS.** On SteamOS without the extra sign-in window, such as a Steam Deck, SkullKey sent every sign-in to Steam's browser. Battle.net and Ubisoft sign in inside their own launcher, so the sign-in stopped with "unsupported store". They now open their launcher, as they do elsewhere. Epic, GOG, Amazon, EA and Xbox are unchanged ([#15](https://github.com/Necrosiak/SkullKey/issues/15)).

Validation: all tests pass, including new ones for this case. Not yet tested on a stock Steam Deck, which I don't have: on my BC-250 these two stores already took the launcher path.

## 1.22.1 — 2026-12-17

### Xbox (experimental)

- **The Xbox runtime, the Proton version that starts the games, was almost never updated.** Opening the tab postponed its check by 6 hours, and the check only ran when a game started. It now updates in the background when you open the Xbox tab, if you already have it, and no longer downloads an update in front of a game launch.
- **Xbox engine 0.2.22** (was 0.2.14). It fixes games whose packages contain empty files, which never finished downloading, and keeps valid progress when a large download is interrupted. Your Microsoft sign-in is kept.
- A runtime that needs a newer engine is now refused before its 380 MB download, not after.
- The backup sign-in window can be downloaded again: its file had been renamed by its authors.

Validation: all tests pass. On a BC-250, an existing sign-in worked unchanged with the new engine, the runtime went from October 28 to December 16, and Retro Classics was downloaded, licensed and opened in fullscreen. Larger games, controller input and the backup sign-in window were not tested.

**Full changelog:** [v1.22.0...v1.22.1](https://github.com/Necrosiak/SkullKey/compare/v1.22.0...v1.22.1)

## 1.22.0 — 2026-12-17

### New look

- **SkullKey now has the same design as BoneCast and Steamcord.** The Quick Access menu, settings, installed games, platforms, free games, dependencies, downloads, store sign-in and Xbox filters use rounded cards with a coloured icon per store.
- The menu shows the current download with its progress, and has a shortcut to the Downloads page.
- Coloured buttons are dark enough for their white text to stay readable, and Steam's high contrast and reduced motion settings are followed.

### Store engines

- **Epic: Legendary 0.21.1.** Existing installs never received newer versions, and the first Bazzite setups were stuck on an old Flatpak (0.20.37) that Flathub no longer carries. SkullKey now updates Legendary by itself after the update, and keeps using the old one until the new one is ready. Your Epic sign-in and installed games use the same folder as before.
- **GOG: gogdl 1.4.1**, which fixes hangs and damaged installs when a patch fails or a download is cancelled.

### Classics Reborn

- **31 more ports and launchers**: Conker, Skate 3, Wind Waker HD, Def Jam: Fight for NY, Yakumo, Diddy Kong Racing, Jet Set Radio Future, Drakengard 3, SSX 3, Mega Man X4 and X5, Shadow of the Colossus (PS4), inFAMOUS 2, The House of the Dead III and others. The [complete list](docs/PORTS-DECEMBER-2026.md) says which original game files each one needs. Descriptions and instructions are in all nine languages.
- **Five projects left the catalogue** because their official download is gone or blocked: Ninja's Dawn, Metroid Prime (PC port), Super Mario Sunshine (PC port), Rage Racer (PC port) and The Darkness Recomp. If you already installed one, it stays in your list and keeps working.
- Ports that need it now start from their own release folder, so they find their bundled libraries.

Validation: on a BC-250 in Game Mode with Decky 4.0.0, the menu, settings pages, Xbox library, a game page, the expanded view and controller navigation were checked, and the automated tests pass. gogdl 1.4.1 and Legendary 0.21.1 were installed and started there, but no game was installed with them. The download progress in the menu was not seen with a real download. All 31 new ports have a working official download; none was played.

**Full changelog:** [v1.21.12...v1.22.0](https://github.com/Necrosiak/SkullKey/compare/v1.21.12...v1.22.0)

## 1.21.12 — 2026-12-17

### Fixes

- **The Quick Access panel showed an error instead of the menu on Decky 4.** Decky 4, which the Steam update of December 17 requires, no longer lists some of Steam's style names the way SkullKey looked for them. SkullKey now asks Decky for them directly, and if one is ever missing again it only loses a bit of styling.

Validation: on a BC-250 in Game Mode with Decky 4.0.0, the Quick Access panel, the expanded view and the Epic, Amazon and Classics Reborn lists open without errors. Installing and launching a game was not tested again; that part did not change. Older Decky versions were not tested again.

**Full changelog:** [v1.21.11...v1.21.12](https://github.com/Necrosiak/SkullKey/compare/v1.21.11...v1.21.12)

## 1.21.11 — 2026-11-10

### Fixes

- Turning off the SkullKey entry in Steam's main menu now lasts after Steam restarts. SkullKey also saves this choice in its own settings, because Steam could reload an older value and bring the entry back (same fix as [Steamcord #86](https://github.com/Necrosiak/Steamcord/issues/86)).

**Full changelog:** [v1.21.10...v1.21.11](https://github.com/Necrosiak/SkullKey/compare/v1.21.10...v1.21.11)

## 1.21.10 — 2026-11-09

### Fixes

- Download sizes and speeds now follow your Steam language (MB/GB in English, Mo/Go in French), on the Downloads page, game pages and the installed games list ([#14](https://github.com/Necrosiak/SkullKey/issues/14)).
- EA: the Game Explorer check now reads installer logs written in UTF-16, so Syndicate's harmless code 3 is recognised. A DirectX failure in the same run is still refused ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).
- EA: older installers that read a staged product key (Battlefield 2142) now log what SkullKey finds in their `autorun.dat`, and the game id is also found in UTF-16 text and in paths written with `/`. Battlefield 2142 still needs to be confirmed ([#10](https://github.com/Necrosiak/SkullKey/issues/10)). The EA client updates automatically.

### Thanks

Thanks to [@bastiHST90](https://github.com/bastiHST90) ([#14](https://github.com/Necrosiak/SkullKey/issues/14)) and [@zavaro](https://github.com/zavaro) ([#10](https://github.com/Necrosiak/SkullKey/issues/10)) for their reports and logs.

**Full changelog:** [v1.21.9...v1.21.10](https://github.com/Necrosiak/SkullKey/compare/v1.21.9...v1.21.10)

## 1.21.9 — 2026-11-06

### Fixes

- EA installs that completed successfully could still be reported as failed, including Burnout Paradise. SkullKey now resolves installation paths across Wine drives, for all EA games and library locations. The EA client updates automatically.

### Known issue

- Battlefield 2142 and Syndicate still have separate installer problems under investigation ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).

### Thanks

Thanks to [@bastiHST90](https://github.com/bastiHST90) for reporting the Burnout Paradise install failure in [#14](https://github.com/Necrosiak/SkullKey/issues/14).

**Full changelog:** [v1.21.8...v1.21.9](https://github.com/Necrosiak/SkullKey/compare/v1.21.8...v1.21.9)

## 1.21.8 — 2026-11-03

### Fixes

- **EA: installs that only failed to register with Windows' game list now finish.** Some older EA installers (Syndicate, Battlefield 1942…) end with code 3 when Windows Game Explorer refuses to list the game, even though the game is fully installed. SkullKey now accepts that case, and only that case; any other installer error still stops the install.
- **EA: product keys for older installers.** Installers from the EA Download Manager era (such as Battlefield 2142) read the product key that the EA app stores in the registry. SkullKey now places your account's key there before the installer starts, as the EA app does. The key never appears in logs. Battlefield 2142 still needs to be confirmed (#10).
- SkullKey's background process now stops on its own if Decky Loader goes away without stopping it, instead of staying in memory.

### Thanks

Thanks to [@zavaro](https://github.com/zavaro) for the detailed logs and registry details in [#10](https://github.com/Necrosiak/SkullKey/issues/10).

**Full changelog:** [v1.21.7...v1.21.8](https://github.com/Necrosiak/SkullKey/compare/v1.21.7...v1.21.8)

## 1.21.7 — 2026-11-02

### New

- **Hide the SkullKey entry in Steam's main menu.** A new option in Settings → General removes the entry from the menu; the Quick Access panel stays available.

### Improved

- **Xbox: engine 0.2.14** (from Xodus Nexus 0.4.2). Games get a working folder for their DLC content at launch, and the "last played" date is read correctly again. The engine is updated automatically.

### Known issue

- Battlefield 2142 still stops at its own registration step, and Syndicate's installer now ends with code 3; both are still being investigated (#10).

**Full changelog:** [v1.21.6...v1.21.7](https://github.com/Necrosiak/SkullKey/compare/v1.21.6...v1.21.7)

## 1.21.6 — 2026-11-01

### Fixes

- **EA: older DirectX setups no longer stop the install.** Some older EA games (Syndicate, for example) install Managed DirectX, which needs .NET. When .NET (wine-mono) was missing from the EA Wine prefix, DirectX setup failed and the game's installer quit. SkullKey now checks for it before each EA install and adds it from the bundled Proton if needed.
- **EA: install folders on drives with spaces in their name.** The install folder is now passed with its drive letter (`F:\SkullKey\…`) instead of the full Linux path, so older installers no longer misread folders like `Samsung SSD 870`. The EA client is updated automatically.

### Known issue

- Battlefield 2142 still stops at its own registration step; that part is still being investigated (#10).

### Thanks

- **zavaro** for testing every build and sending the logs that found both problems (#10).

**Full changelog:** [v1.21.5...v1.21.6](https://github.com/Necrosiak/SkullKey/compare/v1.21.5...v1.21.6)

## 1.21.5 — 2026-11-01

### Fixes

- **EA: older installers get their install folder again.** Some older EA games (Battlefield 2142, for example) received an empty install folder because the quotes around it were mangled on the way to the installer. The EA client is updated automatically to fix this. Battlefield 2142 may still stop on its own registration step; that part is still being investigated.

### Improved

- **GOG: gogdl 1.4.0.** Lighter downloads, and cached download pieces are no longer removed before the files that need them are finished. Updated automatically.

### Thanks

- **zavaro** for the detailed Windows and Linux installer logs that pinned this down (#10).

**Full changelog:** [v1.21.4...v1.21.5](https://github.com/Necrosiak/SkullKey/compare/v1.21.4...v1.21.5)

## 1.21.4 — 2026-11-01

### New

- **An expanded SkullKey view.** Open it from the Steam menu or the Quick Access panel to browse your stores, game pages, downloads and settings with more room.

### Improved

- The Quick Access panel and expanded view use the same store and download controls.
- The sidebar and content scroll separately, with the close button kept in view on smaller screens.
- Interface labels and guides are available in all nine supported languages.

### Fixes

- SkullKey, Steamcord and BoneCast keep separate Steam menu entries without adding duplicates when a plugin reloads.

**Full changelog:** [v1.21.3...v1.21.4](https://github.com/Necrosiak/SkullKey/compare/v1.21.3...v1.21.4)


## 1.21.3 — 2026-10-29

### Fixed

- **EA installs stuck at 99 %** — Maxima kept printing the same progress
  forever once the game's installer ended with an error, so SkullKey never
  saw the install go quiet. SkullKey now reads the installer's own log,
  finishes the install once nothing is left running, and ignores what an
  earlier installation left in that log. Battlefield 1942 was tested through
  installation and launch; Syndicate, SimCity and Battlefield 2142 still need
  confirmation ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).
- **Cancelled EA downloads starting again** — Maxima resumed a cancelled
  install on its own after the next game (measured with a Mass Effect
  download cancelled days earlier). SkullKey clears Maxima's pending queue
  before every install. Downloaded game files are kept.
- **EA games installed without a Steam shortcut** — when EA confirms the
  files are already there, SkullKey adds the missing shortcut instead of
  downloading the game again.
- **Medal of Honor: Allied Assault closing at startup** — a Mesa
  compatibility setting is applied to this game only. Tested on a BC-250
  with Bazzite; other machines and the expansions still need testing.

### Changed

- **EA installer warnings stay visible** — if the game's installer reports
  an error but the game is confirmed installed, its page and the completion
  notification show the installer's code: the game may still fail to start.
- **Updated EA client** — installation failures now reach the command's
  result, and the client passes the account's legacy CD key to installers
  that explicitly ask for one. Battlefield 2142's own installer has not been
  validated yet.

## 1.21.2 — 2026-10-29

### Fixed

- **SkullKey opens again** — 1.21.1 left the menu on the loading spinner for
  everyone. Thanks to [zavaro](https://github.com/zavaro), who found it and
  sent the fix ([#13](https://github.com/Necrosiak/SkullKey/pull/13)).
- **EA installs stuck at 99 %** — once the game was downloaded, a setup
  program the game's installer left open (a DirectX or Visual C++ setup, a
  window that had been answered) kept the install waiting forever. SkullKey
  now closes what the installer left behind and finishes the install. It
  never touches another program running at the same time, and if the
  installer is really waiting for an answer, the download tells you to look
  for its window ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).

### Changed

- **Xbox: engine 0.2.13 and the matching Xodus Nexus runtime** — the fixes
  of Xodus Nexus 0.4.1: Age of Empires IV starts, sign-in works again for
  the Microsoft accounts that failed, and interrupted updates recover
  better. SkullKey updates its engine first, then the runtime, on its own.

## 1.21.1 — 2026-10-28

### New

- **Clear error messages everywhere** — when something goes wrong in any
  store or tool, SkullKey now says what happened and what to do, in your
  language: not enough space, drive full, network problem, sign-in expired,
  game not available for the account, damaged files, no permission to write
  to the drive, or a store tool that didn't start. The tool's own message is
  still shown underneath, and the error window no longer shows empty
  "ActionSet / ActionName" lines.
- **An error log for every error** — each one is saved in
  `~/homebrew/logs/SkullKey/errors/` (sign-in data masked) and the error
  window tells you where, so you can attach it to a report.
- **No more downloads that can't fit** — before an install starts, SkullKey
  checks that the chosen drive has room for the game (Epic, GOG, Amazon,
  Xbox, Classics Reborn; a minimum for the others) and says how much is
  needed and how much is free.

### Changed

- **Xbox: engine 0.2.12 and the new Xodus Nexus runtime** — the runtime now
  comes from its new repository and runs on the C++ XGameRuntime, with the
  fixes of Xodus Nexus 0.4.0 (Halo Infinite, Ori and the Will of the Wisps,
  Like a Dragon: Infinite Wealth, faster Gears start-up). SkullKey's own
  engine follows on its own, and a runtime that needs a newer engine is
  never installed before it.
- **Xbox: shader cache kept per game** between launches (4 GB limit), and
  add-ons that only unlock content are now checked by the game.
- **EA: first install** — while Maxima prepares Proton for EA games (about
  3 GB, only once) the download shows that, instead of a 0 % that looked
  stuck. Thanks to [zavaro](https://github.com/zavaro) for the diagnostics
  ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).

### Fixed

- **Games on a drive that moved** — when a drive comes back at another mount
  point (on Bazzite, Steam's automount and the system's can mount the same
  drive at two different places from one boot to the next), SkullKey finds
  its games again instead of failing to start them.
- **Epic (and Amazon) stuck on "checking status"** — when a system update
  removed the Python their tool was built with, the tool failed silently and
  reinstalling the dependencies didn't help. SkullKey now rebuilds it by
  itself, and a store tool that fails shows its real error. Thanks to
  [bastiHST90](https://github.com/bastiHST90) for the report
  ([#12](https://github.com/Necrosiak/SkullKey/issues/12)).

## 1.21.0 — 2026-10-25

### New

- **Downloads page** — one download at a time across every store, on a
  dedicated page (Select button, the downloads button of the store tabs, or
  the new top bar icon, reachable with the controller). Steam-like banner
  with the game art, a speed graph, network and peak speed, data and install
  progress and the destination drive, then the queue with Download now and
  Remove.
- **Pause and resume on every store** — Epic, GOG and Amazon downloads that
  stall restart by themselves; downloads interrupted by a shutdown or a Steam
  restart resume, and a failed Xbox download keeps its files.
- **Switch account** — next to Log out on Epic, GOG, Amazon, EA and Xbox:
  keep several accounts signed in on the device and switch between them
  without signing out. Downloads and games of that store must be closed
  while switching.
- **Installed games** — size on disk and Delete for every installed game
  (Epic, GOG, Amazon, EA, Xbox, miHoYo, Discs & Installers).
- **Libraries refresh themselves** in the background (every 30 minutes, and
  when a store tab opens).
- **Logos for every game** — from the Steam store page, or from SteamGridDB
  with your own optional key in Settings.
- **Free games** — notifications and a settings page for Epic, GOG, Steam,
  Prime Gaming, Ubisoft, Battle.net, EA and itch.io.
- **Steam collections** — installed SkullKey games are grouped in a
  collection named after their store.
- **Xbox: download size** shown before installing.
- **Classics Reborn: 16 new recompilations**, among them Bloodborne (bbport),
  Silent Hill: Downpour, Deadly Premonition, Dead Rising 2 Case Zero and Case
  West, Crackdown, Mario Kart 64, Pokémon Snap, Eternal Darkness and
  Dragon Quest VIII.

### Fixed

- **Download speed for every store** — measured for the stores that do not
  report it, and averaged for stores that download in bursts (EA), instead of
  dropping to 0 between bursts.
- **Xbox: a just-released game no longer opens as "Unknown game"** when its
  package had not been checked yet.
- **Xbox: failed downloads tell why** — the error shows the engine's own
  reason and keeps it in `logs/<game id>-download.log`.
- **Xbox: first launch of a new game** — the game prefix is created where
  Proton expects it.
- **Epic** — uninstall removes the empty game folder and crash-report
  leftovers; games known only to legendary can be measured and moved.

## 1.20.2 — 2026-10-22

Replaces 1.20.1, which was withdrawn: opening an Xbox game page could take
up to 30 seconds and freeze the SkullKey panel meanwhile.

### Fixed

- **Xbox: game pages open instantly again** — a game page no longer asks the
  Xbox engine to re-check the whole library, and checks that fail are
  remembered for a few hours instead of being retried on every page.
- **Updates: the "active at next Steam start" notice works again** — when
  Decky could not be restarted after an update, the notice crashed instead
  of being shown.
- **Xbox: controller focus is visible on the filters** — the All / Owned /
  Game Pass / Free / Installed buttons (and Move / Manage in Installed games)
  now show a clear white ring under the controller selection.
- **Xbox: games no longer flagged unsupported by mistake** — when the Xbox
  engine failed or timed out while checking a game, the game was wrongly
  remembered as not installable for a week. It is now checked again instead.

### New

- **Xbox: "Not supported" filter** — games your account owns or gets with
  Game Pass but that SkullKey cannot install yet (older Xbox package format,
  or games that need a third-party launcher) are listed under their own
  filter instead of being hidden. Their page explains why, and the Install
  button is greyed out.

### Changed

- **GOG: gogdl 1.3.1** — removes folders left empty after an update. Existing
  installs are upgraded automatically.

## 1.20.0 — 2026-10-22

### New

- **Xbox (experimental)** — your Microsoft Store / Xbox PC games, without
  Xodus Nexus: sign in from Game Mode in Steam's own browser; the grid shows
  the games you own, Game Pass games while your subscription is active, and
  free-to-play games (popular list and search). Install with the drive picker,
  play through the Xodus engine and its Proton runtime, uninstall. Additional
  content you own (DLC, and campaigns sold as content, like DOOM Eternal's) is
  installed with the game and checked at every launch. Games start in Steam's
  language, sign in to Xbox in-game, and get daily automatic updates. Games
  already installed by Xodus Nexus are picked up. Suggested by
  [bastiHST90](https://github.com/bastiHST90) in
  [#11](https://github.com/Necrosiak/SkullKey/issues/11).
- **Settings → Installed games** — every installed game, grouped by platform,
  with its page one press away. GOG, Amazon, Epic, Xbox, Classics and Discs &
  Installers games can be moved to another drive (the Steam shortcut follows).
- **Xbox filters** — All, Owned, Game Pass, Free and Installed above the grid.
- **Settings → Platforms** — switch off the stores and media sections you do
  not use; their tab disappears from the store and the menu.
- **Anti-cheat warning** — any store's game page warns when the game's
  anti-cheat does not run on Linux (data from AreWeAntiCheatYet).

### Changed

- **EA is no longer experimental** — the tab is now simply "EA / Maxima".
- New tab icons for Xbox, EA, Minecraft and Discs & Installers; Xbox sits right
  after GOG.
- Store grids always take focus on their first game.
- A game page opened straight from the Steam library after an update no longer
  shows "Action not found".

### Known limitations (Xbox)

- Games packaged in the older EAPPX format (for example Phantom Dust) cannot
  be installed by the Xodus engine yet and are hidden.
- Games with an anti-cheat that blocks Linux (for example Mecha BREAK) install
  but do not start; their page says so.
- Games take longer to start than on Windows: the engine decrypts them at each
  launch, and the first launch also prepares their Proton prefix.
- The Microsoft sign-in is kept in a private file
  (`~/.xodus-keyring.ron`), like other launchers keep theirs, instead of KDE
  Wallet, so no wallet password is ever asked in Game Mode.
- EA games are not updated automatically: Maxima has no update command yet.

## 1.19.0 — 2026-10-20

### New

- **Discs & Installers** — a new tab to install Windows games from your own
  media, with no account: disc images (ISO, BIN/CUE, MDF/MDS, IMG, NRG),
  inserted CDs, DVDs and Blu-rays (internal or USB drives), offline installers
  such as GOG's, or ready-to-play folders. *Scan a folder* finds disc images
  and installers in a folder like Downloads. The installer runs in Game Mode
  as the game's own Steam shortcut (hold the STEAM button: right stick moves
  the mouse, RT clicks); SkullKey then suggests the game's executable, points
  the shortcut at it and adds artwork. Uninstalling can keep the game's saves.

## 1.18.3 — 2026-10-18

### Changed

- **EA installs: clearer status at the end** — once the download reaches
  99 %, SkullKey now says it's waiting for EA's installer to finish instead of
  looking stuck, and keeps a small diagnostic of each install step (no logs,
  paths or account data) to help track down installs that never finish
  ([#10](https://github.com/Necrosiak/SkullKey/issues/10)).
- **EA installs** — a game folder holding only empty files is no longer
  counted as installed.

## 1.18.2 — 2026-10-15

### Fixed

- **Steam-browser sign-in** — fixed a startup regression introduced in
  v1.18.1 that could stop login before the browser opened.
- **Existing EA sessions** — an already signed-in Maxima session is now
  accepted without requiring a new browser login.

### Notes

- **SteamOS testing needed** — please test EA sign-in from Game Mode on
  SteamOS, especially on Steam Deck and Steam Machine. Automated tests pass,
  but the Steam-browser login flow still needs confirmation on those systems.

## 1.18.1 — 2026-10-14

### Fixed

- **EA sign-in on a stock Steam Deck** — SkullKey signs in through Steam's
  own browser there, and that path didn't handle EA yet, so login stopped
  right away. EA now signs in that way too, with no extra install needed.
  Reported by [bastiHST90](https://github.com/bastiHST90) in
  [#9](https://github.com/Necrosiak/SkullKey/issues/9).

## 1.18.0 — 2026-10-12

### New

- **82 more Classics** (150+ in total), each installed from the project's
  official release, with your own game files:
  - **N64** — Rocket: Robot on Wheels, Glover, Castlevania 64, Mega Man 64,
    Duke Nukem: Zero Hour, Pokémon Snap, GoldenEye 007, Wave Race 64, Body
    Harvest, Blast Corps, Tetrisphere, Snowboard Kids 1 & 2, Pokémon Stadium,
    Dr. Mario 64, Beetle Adventure Racing, Ogre Battle 64, the AKI wrestling
    games and more
  - **GameCube / Wii** — Metroid Prime, Super Mario Sunshine, Pikmin, Super
    Smash Bros. Melee, Soulcalibur II, Super Mario Strikers, Mario Strikers
    Charged, Kirby's Return to Dream Land
  - **SNES / GBA / DS / GBC** — Super Mario World, Mega Man X, Super Metroid,
    Donkey Kong Country, EarthBound, Mario Kart: Super Circuit, Pokémon
    Emerald and Crystal, Zelda: Oracle of Ages / Seasons, Metroid Prime Hunters
  - **PlayStation / PS2** — Silent Hill, The Legend of Dragoon, Crash Team
    Racing, Vandal Hearts, Einhänder, Bloody Roar II, Syphon Filter, Yu-Gi-Oh!
    Forbidden Memories, Serial Experiments Lain, Sly Cooper, ICO
  - **Xbox 360** — Dead Rising 2: Case Zero & Case West, The Darkness, Army of
    Two, Need for Speed: Most Wanted, Forza Horizon, Tony Hawk's Project 8,
    Deadly Premonition, King Kong, Geometry Wars 2, Hard Corps: Uprising, Sonic
    Free Riders, Dragon Ball Z: Burst Limit, Symphony of the Night (XBLA)
  - **PC engines** — UZDoom, dsda-doom, Raze (Duke Nukem 3D, Blood, Shadow
    Warrior…), NBlood, RBDOOM-3-BFG, vkQuake2, OpenLoco, Julius (Caesar III),
    OpenTyrian, FreeSynd
- **Update button for Classics** — when a newer build is out, an *Update*
  button shows up next to *Play*, and the page says which version is
  available. Your ROMs, saves and settings are kept. Automatic daily updates
  keep working as before.
- **EA games in your language** — EA now runs on Maxima rebuilt with a small
  patch: games are told the language you picked (or your Steam language), like
  the EA app does. STAR WARS Jedi: Fallen Order now starts in French when
  Steam is in French. Only the localized files you need are kept after
  install.
- **EA game pages** — description, genres, developer, publisher and release date, in your language
  when Steam has one.

### Fixed

- Classics shipped as `.7z` or `.rar` archives now extract.
- Windows-only Classics find their game executable on their own.
- EA: a game your account can no longer play (expired subscription) now says
  so instead of failing silently.
- EA: an install interrupted and restarted elsewhere no longer resumes from
  stale files.

## 1.17.0 — 2026-10-11

### New

- **EA games** *(experimental)* — a new EA tab, powered by
  [Maxima](https://github.com/Starkka15/Maxima). Sign in from Game Mode, see
  your whole EA library with its artwork, install, play through Proton and
  uninstall. Tested on Dead Space 2, Theme Hospital and STAR WARS Jedi: Fallen
  Order. Requested by [zavaro](https://github.com/zavaro) in
  [#6](https://github.com/Necrosiak/SkullKey/issues/6).
- **Game language for EA** — follows your Steam language by default, or pick
  one in the EA tab settings. A few games (Jedi: Fallen Order) still start in
  English and have no language option of their own.
- **Choose the drive at install** — Epic, GOG, Amazon, EA, miHoYo and Classics
  now ask where to install: system drive (default, same folders as before),
  microSD, USB or internal drives, with free space and SSD/HDD shown. Games go
  to `SkullKey/<store>/<game>` on the chosen drive.

### Fixes

- Store tabs always appear in the same order: stores first, then miHoYo,
  Minecraft and Classics.

## 1.16.0 — 2026-10-11

- Notify after automatic Classics updates, including failed installations;
  selecting the notice opens the game's Steam library page.
- Fix stale release-cache reuse during automatic updates, detect rolling
  assets updated twice on the same day, and fall back to a compatible official
  release when the latest release has no suitable asset.
- Fix five release asset filters and use OpenEnroth's official Linux Flatpak.
  Existing native OpenEnroth data is retained but may need copying into the
  Flatpak data directory shown on its page. Ninja's Dawn's upstream currently
  returns HTTP 404; existing installs remain, but downloads/updates cannot
  succeed until its official source is available again.
- Preserve existing ROMs, saves and configuration files when merging archive
  updates. Allow long-running port installers to finish during daily updates.
- Include Steam covers, banners, heroes, logos and icons for both new ports.
- Fix automatic Proton selection using Steam's actual compatibility-tool name.

- Show file-copy paths relative to the user's home (`~/…`) for all Classics
  ports and all nine languages. Real paths remain calculated per user, not
  tied to Bazzite or any particular distribution.
- Add Animal Crossing (GameCube) PC Port to Classics from its official
  Windows-only playtest release, configured for Proton until the upstream
  native Linux build exists. Requires the user's own USA disc image.
- Add P.T. PC Port to Classics using its official Linux setup, which imports
  game files from the user's own PS4 fake PKG before creating the shortcut.
  Encrypted store PKGs are not supported. Neither entry downloads or includes
  game data.

## 1.15.5 — 2026-10-10

- Close SkullKey game-detail dialogs when Steam navigates away, and dispose
  their navigation observers when the dialogs close. This prevents stale modal
  callbacks from affecting later Steam navigation. Candidate fix for the UI
  sound regression reported in [#8](https://github.com/Necrosiak/SkullKey/issues/8);
  validation on the affected Steam Deck is still pending.

## 1.15.4 — 2026-10-09

- Restore the missing Fall Guys artwork in Steam. The game is retired from
  Steam's store search but its official transparent library logo is still
  hosted by Steam. SkullKey now uses that verified artwork when it refreshes
  the shortcut, without reinstalling the game.

## 1.15.3 — 2026-10-09

- Stop logging full Epic, GOG and Amazon game-launch arguments. Epic launch
  arguments can contain a temporary authentication code, so per-game logs
  must not copy them. Existing log files are not changed; redact them before
  sharing. Discovered while investigating [#7](https://github.com/Necrosiak/SkullKey/issues/7).
- The remaining Fall Guys custom-prefix failure reported in #7 is still under
  investigation; the reporter's prefix was already user-owned before v1.15.2.

## 1.15.2 — 2026-10-09

- **Custom Proton prefix location:** fixed an empty, unusable prefix after
  installing an Epic, GOG or Amazon game. Decky creates the directory as root;
  SkullKey now gives the newly created prefix to the Steam user before Proton
  starts. It also repairs the empty root-owned prefix left by the earlier
  version inside the user's home directory. Reported in [#7](https://github.com/Necrosiak/SkullKey/issues/7).

## 1.15.1 — 2026-10-08

- Selecting a launch-options notification opens that game's Steam library page.
  Selecting an automatic-update failure opens SkullKey's About/update page.
- These status notices are silent instead of sounding like incoming chat.
- Notification clicks use the safe Steam chat-route technique from
  [Steamcord PR #71](https://github.com/Necrosiak/Steamcord/pull/71), isolated
  from real Steam chats and the other plugins' notifications.

## 1.15.0 — 2026-10-07

### New

- **Choose where Proton prefixes go.** Epic, GOG and Amazon games no longer
  have to put their Wine prefix in Steam's `compatdata` folder: pick another
  folder in the About tab (for example `~/Games/prefixes`) and new installs use
  it. Existing games keep their current prefix. Requested by
  [bastiHST90](https://github.com/bastiHST90) in
  [#5](https://github.com/Necrosiak/SkullKey/issues/5).
- **Proton manager.** The About tab can now download the latest GE-Proton or
  CachyOS Proton build into Steam's `compatibilitytools.d`, without leaving
  Game Mode. Restart Steam once afterwards so it lists the new version.
- **16 new Classics (68 in total)**, each installed from the project's own
  official release:
  - N64: Banjo-Kazooie, Goemon 64, Harvest Moon 64, Donkey Kong 64 and
    Bomberman 64 Recompiled
  - Game Boy: Gen1Recomp (Pokémon Red/Blue/Yellow)
  - Xbox 360: Lost Odyssey, The Simpsons Game, Spider-Man: Edge of Time,
    'Splosion Man, Pacific Rim, Real Steel and The Maw
  - Windows builds through Proton: Fable II Recompiled, Ninja's Dawn
    (Ninja Gaiden II) and Halo: Combat Evolved (OpenCE)

  As always, none of them ship game data: you need your own copy of the game.
  For Fable II, drop your own disc image into the game folder and SkullKey
  extracts what the recompilation needs; only the Game of the Year editions it
  checks for are accepted.

### Improved

- **Proper Steam artwork for every Classic.** Each one now gets a matching
  cover, banner, hero image, logo and icon instead of the developer's avatar
  or a generated tile.
- Classics whose release asset is a zip around a `.tar.gz` now unpack in one go.

## 1.14.2 — 2026-10-04

### Fix

- **No Log out button on Ubisoft and Battle.net.** Once you were logged in,
  these two stores hid their whole login bar, so Log out (and Ubisoft's new
  Remove client button) couldn't be reached. The bar now always shows, like on
  the other stores. Reported by [bastiHST90](https://github.com/bastiHST90) in
  [#4](https://github.com/Necrosiak/SkullKey/issues/4).

## 1.14.1 — 2026-10-04

### Fixes

- **An "Action not found" error popped up on Epic, GOG, Amazon and Battle.net**
  every time you opened them. The new Ubisoft "Remove client" button was
  looking for its action on every store; it now only does so on Ubisoft.
  Reported by [bastiHST90](https://github.com/bastiHST90) in
  [#4](https://github.com/Necrosiak/SkullKey/issues/4).
- **The settings icon showed the same error** on stores without settings
  (Ubisoft, Battle.net, Minecraft and others). It now only shows on stores
  that have a settings page.

## 1.14.0 — 2026-10-04

### Epic, GOG and Amazon login on stock SteamOS

Reported by [bastiHST90](https://github.com/bastiHST90) in
[#4](https://github.com/Necrosiak/SkullKey/issues/4), on a Steam Deck OLED.

The login window for these three stores needs GTK and WebKit for Python, which
SteamOS doesn't ship, so logging in was impossible on a stock Steam Deck. The
error also told you to install them with `pacman`, which fails on SteamOS's
read-only system.

- **When those packages are missing, the login page now opens in Steam's own
  browser.** Log in as usual: SkullKey picks up the login by itself, closes the
  browser and brings you back to the store page. Nothing to install.
- Where GTK and WebKit are available, the login window works as before.

### Ubisoft Connect

- **Covers and logos without Pillow.** The artwork is drawn with a Python
  library that SteamOS may not ship; without it, games had no artwork at all.
  They now show the store's original images instead. Same for Battle.net.
- **Remove the client.** A new button next to Log out deletes Ubisoft Connect
  and its Wine prefix. It asks first, showing the size and the installed games
  it will delete, since games install inside the prefix by default.

### Fixes

- The title of error messages was always in French; it now follows your
  language.
- GOG's login tokens were written to `goglogin.log`; only errors are logged
  now.

## 1.13.0 — 2026-09-27

### Battle.net and Ubisoft Connect (experimental)

Two new stores, built on the official Windows clients rather than a
command-line tool: neither Blizzard nor Ubisoft offers one. Each client runs in
its own shared Proton prefix, set up the first time you open the store.

- **Log in once, in the client itself.** SkullKey then reads your library from
  the client's own local data: the games you own show up with their artwork, and
  installed ones are detected.
- **Install opens the client on the game's page**, with the install button
  ready: one press on your controller confirms it. The client's own download
  runs from there, and SkullKey follows its progress.
- **Play starts the game directly.** The client starts hidden, launches the
  game and is closed when you quit, so you land back in Steam instead of on a
  store page.
- **Ubisoft Connect's in-game overlay is turned off**, because it swallows
  controller input while it runs.
- **Updates and uninstalls stay with the clients**, which already handle them.
  Uninstalling from SkullKey removes the shortcut and tells you where to finish.

Known issue: Ubisoft Connect's embedded browser occasionally crashes right
after launching a game. The client then restarts on its own and the game loses
it; quitting and launching again works.

### A successful update now says so

After installing an update, the About page went back to "Up to date", exactly
like a click that did nothing. It now reads "Updated to X ✓", with a note to
close and reopen the Quick Access menu. Same fix as
[Steamcord #52](https://github.com/Necrosiak/Steamcord/issues/52), reported by
[@bastiHST90](https://github.com/bastiHST90).

## 1.12.6 — 2026-09-22

### Updates that installed but never loaded

Installing an update wrote the new files and stopped there: the plugin reload
that should follow could never happen, so the update only took effect at the
next boot — with nothing said about it either way. Two measured reasons: Decky's
loader is a PyInstaller bundle, so every plugin backend inherits its library path
and `systemctl` cannot even start from one; and restarting a system service is
refused to a plugin that does not run as root. Nothing read the result.

The update button now asks the loader — which does run as root — to reload this
plugin alone, and reports the new version when it is done. Automatic updates say
the update takes effect the next time Steam starts, instead of claiming a reload
that never came.

Found through [Steamcord #52](https://github.com/Necrosiak/Steamcord/issues/52),
reported by [@bastiHST90](https://github.com/bastiHST90); the same defect was in
this plugin.

### Unload

Stopping the internal web server now happens last, after the background tasks
have been cancelled and the cache cleared. During an unload that stop waits on
its own handlers and never returns, which used to take the rest of the cleanup
down with it and cost a five-second kill on every reload.

## 1.12.5 — 2026-09-15

### Notifications wait until you stop streaming

A Steam notification that pops up while you are live ends up in the video:
gamescope draws it over the game, and that is the picture a stream captures.
SkullKey's notifications are now **held while you are live** and shown once the
stream ends.

It follows the *Streamer mode* setting in
[Steamcord](https://github.com/Necrosiak/Steamcord) (Automatic, Always on, Off):
*Automatic* holds them during a Discord Go Live or a
[BoneCast](https://github.com/Necrosiak/BoneCast) stream or recording, *Always on*
covers OBS and any other streaming software. Without Steamcord, they are held
while BoneCast is live or recording.

## 1.12.4 — 2026-09-13

### Updates no longer stop at the first thing they cannot write, or at DNS

Two separate faults, both silent:

- The update was applied file by file and gave up on the first one it could not
  write — leaving the plugin **half updated**, part old code and part new. It now
  surveys everything first: a code file it cannot write cancels the update
  without touching anything, while documentation, licences and `plugin.json`
  are skipped and the update proceeds.
- The release check ran once, a few seconds after boot, which is often **before
  the network is up** — and nothing retried, so the plugin stayed on its version
  until a boot that happened to be luckier. It now retries while the failure is
  the network. On the machine this was found on, three boots out of four had
  been dying on `Temporary failure in name resolution`.

When an update genuinely cannot be applied, the plugin now says so instead of
writing one line to a log nobody reads.

## 1.12.3 — 2026-08-30

Signing in to Epic, GOG or Amazon appeared to do nothing: the store kept asking
for a login even though the credentials had been written to disk. They were —
one directory away from where SkullKey looked for them.

### Fixed

- **Store logins were written outside the account space they are read from.**
  SkullKey keeps each Steam account's store logins under
  `accounts/<steamid>/`, resolved by `scripts/settings.sh`. The login helpers
  are launched directly by Steam and source only their own store's
  `settings.sh`, where the account directory silently fell back to the runtime
  root. So `legendary auth` wrote to `<runtime>/legendary` while the status
  check read `accounts/<steamid>/legendary` and reported `<not logged in>`
  forever. All three stores shared that fallback, which is why all three
  behaved the same way. Each store's `settings.sh` now resolves the account
  space properly when it is invoked on its own.
- **Existing installations recover without signing in again.** Credentials and
  databases stranded in the runtime root, or in the `default` space used when
  Steam is not yet running, are adopted by the active account. Only what the
  account space is missing is moved: nothing is overwritten and nothing is
  deleted. A store directory that already exists is completed entry by entry,
  since a `legendary status` leaves an empty one behind that would otherwise
  block the recovery.
- **The Epic login window no longer reports a failure on every page it loads.**
  It attempted to parse each finished page as JSON, including the sign-in form,
  filling the log with `Expecting value: line 1 column 1 (char 0)` and making
  ordinary navigation look like a fault.

Thanks to [@tobal37](https://github.com/tobal37), whose diagnostic output
located the stranded `user.json` and settled this
([#3](https://github.com/Necrosiak/SkullKey/issues/3)).

## 1.12.2 — 2026-08-25

### Fixed

- **GOG could remain permanently unavailable on Python 3.14 distributions.**
  CachyOS attempted to build gogdl 1.3.0's native xdelta3 extension during
  first-run provisioning, but the build failed and left no executable behind.
  SkullKey now downloads Heroic's official architecture-specific gogdl 1.3.0
  standalone release and verifies its SHA-256 before installing it. This also
  removes the compiler and Python-header requirement on every distribution.
- **Dependency provisioning failures were reported as successful.** The
  top-level ensure task now checks each installed executable, returns a failure
  status when any store dependency is still missing, and points the backend log
  at `ensure_deps.log` instead of writing the misleading `ensure finished` line.

## 1.12.1 — 2026-08-25

### Fixed

- **Epic login closed immediately on systems using SkullKey's native
  Legendary environment.** Steam does not give temporary shortcuts an
  interactive standard input, so Legendary could not receive the authorization
  code it asks users to paste and exited with `EOFError`. Epic now uses
  SkullKey's embedded GTK/WebKit login window, captures the authorization code
  automatically and passes it to Legendary non-interactively.
- **Missing GTK/WebKit packages now produce an actionable error for every store
  login.** Epic, GOG and Amazon all check their graphical login dependencies
  before opening the temporary shortcut and show the distro-specific install
  command when they are absent. GOG previously opened and closed immediately
  with `Namespace WebKit2 not available`; Amazon already had the check.

## 1.12.0 — 2026-08-25

### Fixed

- **Store logins appeared to be lost after a Steam update — Epic, GOG and
  Amazon alike.** You could sign in, the sign-in would succeed, and the store
  would still say you were not connected.

  SkullKey keeps each store's session under the *active Steam account*, so two
  people sharing a console do not inherit each other's libraries. Finding that
  account relied on two things Steam has since changed: `registry.vdf` no longer
  publishes a numeric `ActiveUser`, and `loginusers.vdf` no longer carries
  `MostRecent`. Both probes came back empty, so SkullKey fell back to a generic
  profile — an empty one — while the real session sat untouched in the folder
  belonging to the actual account.

  Epic showed it worst, because its configuration is reached through a symlink
  that was being repointed at the empty profile on every run. GOG and Amazon
  were simply looked up in the wrong place.

  The active account is now resolved from `AutoLoginUser` and matched by account
  name, then from `AutoLogin`, then from the most recent `Timestamp` — with the
  older `ActiveUser` and `MostRecent` keys still honoured, so an older Steam
  keeps working exactly as before.

  Existing sessions are not lost: they are still in the account folder they were
  written to, and become visible again as soon as the account is detected
  correctly.

## 1.11.4 — 2026-08-09

### Fixed

- **A failed automatic update was reported as a success.** `apply()` returns a
  dict, and `{"ok": False, "error": …}` is always truthy in Python, so the
  boot-time auto-updater restarted Decky after a failure as if the update had
  landed — repeating on every boot, since the installed version never changed.
  It now reads the result and logs why it gave up. (The manual update button
  already checked it properly.)

## 1.11.3 — 2026-08-09

### Fixed

- **`RecursionError` on every plugin unload**
  ([#2](https://github.com/Necrosiak/SkullKey/issues/2)). Whenever the plugin
  was unloaded — Decky restarting, Steam shutting down, the plugin being
  disabled — the backend log ended on a `RecursionError` raised deep inside
  `Task.cancel()`. The unload routine collected the tasks to cancel with
  `asyncio.all_tasks()`, which includes the *currently running* task, so the
  unload coroutine cancelled itself and then waited on itself. Everything
  after that point was skipped, including clearing the action cache. It now
  tracks its own background tasks and cancels only those.

  Nothing was visible while playing — this happens on the way out — but the
  teardown never completed, and that is the kind of thing that turns into a
  hang at shutdown later.

- **Background tasks could be collected mid-execution.** The four tasks
  started at boot were created without keeping a reference, and asyncio only
  holds a weak one, so Python was free to garbage-collect a task while it was
  still running. They are now held for their whole lifetime.

- **Controller navigation in the About tab.** `flow-children="horizontal"` is
  not a value the Steam client's focus engine accepts; it fell through to a
  default branch that logged `Unhandled flow-children` on every render and
  returned no flow at all. Replaced with `row` (fixed in the repository on
  2026-07-23, but never shipped in a release until now).

## 1.11.2 — 2026-07-22

### Fixed

- **In-plugin updates still failed on root-owned installs.** v1.11.1 replaced
  files through a temp file and `os.replace`, which needs write permission on
  the *directory* — and Decky owns the plugin's top-level directory itself.
  Writing in place is now used as a fallback when the temp file cannot be
  created but the destination exists and is writable.

## 1.11.1 — 2026-07-20

### Fixed
- **In-plugin updates failed on root-owned installs.** The updater overwrote
  files with `shutil.copy2`, which ends with a `chmod` on the destination —
  something a non-root process cannot do on root-owned files even when they
  are world-writable. Files are now replaced via a temp file + atomic
  `os.replace`, which only needs write permission on the directory — and
  every replaced file becomes owned by the user, so a root-owned install
  heals itself as it updates.

## 1.11.0 — 2026-07-13

### Added
- **⛏️ Minecraft tab** — a new store tab with everything Minecraft,
  installed through the legitimate launchers (owning the game is required,
  both launchers enforce their own login):
  - **Java Edition** through [Prism Launcher](https://prismlauncher.org)
    (official AppImage, auto-updated). Prism arrives pre-configured —
    language from the console locale, automatic Java download, no setup
    wizard: the only first-launch step is the Microsoft sign-in — and a
    "Vanilla" instance is created for you, so the Steam shortcut boots
    straight into the game once logged in.
  - **Bedrock Edition** through the community
    [mcpelauncher](https://mcpelauncher.readthedocs.io) (installed from
    Flathub, kept current daily). Sign in with a Google account that owns
    Minecraft on Google Play; native controller support makes it the best
    fit for Game Mode.
  - **Modrinth modpacks** — the most-downloaded packs on display and the
    store filter doubles as a live search over all of Modrinth. Each pack
    installs as its own Prism instance with its own Steam shortcut: the
    `.mrpack` index is resolved headlessly (parallel mod downloads with
    SHA-1 verification, overrides, pack icon) — no launcher UI involved.
  - **Prism Launcher** utility entry for managing accounts, individual
    mods and resource packs.
- **Version picker** — a "Version" editor in the game's Config menu (Java
  and every modpack): keep **Latest (auto-update)** for daily silent
  updates, or pin any exact version (every Minecraft release for Java, any
  Modrinth version for a pack). Pinning stops auto-updates for that item
  and re-syncs it immediately.
- **Automatic world backups** — worlds are snapshotted before every
  version change and before uninstalling (a downgrade can refuse or corrupt
  worlds created on a newer Minecraft). The last 3 snapshots per instance
  are kept in `~/.local/share/skullkey-saves/minecraft` — outside the game
  folders, so they survive a full uninstall — and a **Restore worlds
  backup** action in the game menu brings the newest snapshot back (the
  current worlds are snapshotted first, so a restore never loses anything).

## 1.10.0 — 2026-07-12

### Added
- **💾 Save backup & restore** — two new actions in the game menu of the
  Epic, GOG and Amazon stores (installed games only):
  - **Backup saves** snapshots the game's progression into
    `~/.local/share/skullkey-saves`;
  - **Restore saves** (with confirmation) puts the files back at their
    original locations.
  Powered by [ludusavi](https://github.com/mtkennerly/ludusavi): a native
  binary from `PATH` is used when present, otherwise the latest release is
  downloaded automatically into an isolated directory (isolated XDG dirs —
  your own ludusavi setup is never touched). The game is matched against the
  ludusavi manifest from its store title, and the backup scans the game's own
  Proton prefix (`compatdata/<id>/pfx`), so each Steam account's saves stay
  separate.
  Note: a "No save files found" result can be legitimate — some games only
  create their save folder after the first manual save.

## 1.9.0 — 2026-07-10

### Added
- **Classics Reborn grows to 52 ports** — 5 more legendary classics:
  **Freespace 2** (FreeSpace Open engine), **Unreal Tournament (1999)**
  (OldUnreal patch 469, native 64-bit Linux client), **LEGO Island**
  (isle-portable decompilation), **Freelancer** (Librelancer engine) and
  **Might and Magic VI–VIII** (OpenEnroth). Official Linux release binaries
  only, descriptions and original-files instructions in 9 languages.
- **docs/OS-NOTES.md** — per-distro package notes (Arch/CachyOS, Fedora,
  Bazzite/SteamOS, Debian/Ubuntu, openSUSE) for every feature that touches
  the system, linked from the READMEs.

### Changed
- The port executable finder now accepts glob hints (needed when the binary
  name is versioned, like Freespace 2's AppImage).
- READMEs (9 languages) refreshed: new "Issues & ideas — don't hesitate!"
  section explaining exactly what to include in a report, updated Classics
  count and the per-distro notes link.

## 1.8.2 — 2026-07-10

### Fixed
- **Debian/Ubuntu: store dependencies now install correctly — or say exactly
  why not.** Stock Debian/Ubuntu passes the old `import venv` probe but cannot
  actually create a virtualenv (`ensurepip` is stripped from the base python
  package), so the Epic/GOG/Amazon clients silently failed to build. The probe
  now tests `ensurepip`, and when no usable python is found the log shows the
  exact install command for the detected OS
  (`sudo apt install python3 python3-venv`, `sudo pacman -S python`, …).
- **Protontricks button: clear error instead of a dead path.** Without a
  native protontricks and without flatpak, the button used to point at a
  nonexistent `/bin/flatpak` and fail silently; it now shows what to install.

### Added
- openSUSE (`zypper`) is now covered by the OS-specific install hints.

## 1.8.1 — 2026-07-09

### Fixed
- **Update failures are now visible.** When installing an update fails (for
  example on a root-owned local install: Permission denied), the About panel
  shows the error instead of staying on "updating…" forever.

## 1.8.0 — 2026-07-09

### Changed
- **Stand-alone across distros — one build that checks what the machine has.**
  Nothing is assumed installed anymore: every external tool is detected at
  runtime, and when something is missing the plugin shows the exact install
  command for the detected OS (pacman / rpm-ostree / dnf / apt).
- **Epic no longer requires flatpak.** legendary now installs into a dedicated
  pip venv (same model as GOG/Amazon) when the legendary flatpak is not
  present; an existing flatpak install keeps working and stays preferred.
  Both backends share the same per-Steam-account login, so switching is
  seamless. Fixes the Epic tab erroring out on CachyOS/Arch installs without
  flatpak.
- **Epic dependencies now auto-provision at boot** like GOG and Amazon (small
  self-contained venv, silent).
- **protontricks**: the native binary is preferred when present; the flatpak
  remains the fallback.

### Added
- **Amazon login pre-check.** The login window needs the system GTK3 + WebKit2
  python bindings (present on Bazzite, not on stock Arch). The login button now
  checks them first and shows the exact package command for your OS instead of
  silently never opening a window.
- **git presence check** before installing nile (it is built from a local
  clone), with a clear message when missing.

## 1.7.0 — 2026-07-06

### Added
- **Classics Reborn grows to 47 ports** — 8 more open-source native ports &
  recompilations of classics: OpenTESArena (The Elder Scrolls: Arena),
  Arx Libertatis (Arx Fatalis), BStone (Blake Stone), OpenJazz (Jazz
  Jackrabbit), OpenBOR (Beats of Rage engine), OpenRA: Tiberian Dawn (C&C) and
  OpenRA: Dune 2000, and Warzone 2100. Official Linux release binaries, with
  original-files instructions in 9 languages.

## 1.6.0 — 2026-07-06

### Added
- **Voice-over picker** for miHoYo games. The game menu now has "Voice: English
  / 日本語 / 中文 / 한국어 / match console language" entries — pick a dub
  language and the pack is set and downloaded (for an installed game). Builds on
  the voice management added in 1.5.0.
- **Disk-space precheck.** The game size now also shows the free space on the
  install drive, and flags a fresh install that wouldn't fit
  ("⚠ not enough free space") before you start it.

## 1.5.0 — 2026-07-06

### Added
- **Verify & Repair for miHoYo games.** The "Verify / Repair" button now does a
  real integrity check: every file is re-hashed against the manifest (the
  trust-the-registry shortcut is bypassed) and only the corrupted or missing
  files are re-downloaded. Useful after a crash, power loss or a bad update.
- **Voice-over pack management for miHoYo games.** A fresh install now
  auto-selects the dub language pack matching the console language (English
  fallback for languages without a native VO) instead of leaving it to the
  in-game downloader. The selection is stored per game; `get-voices` /
  `set-voices` backend actions expose available packs and let the choice change
  (a picker UI can build on them). Existing installs are left untouched — no
  surprise multi-GB voice download.

## 1.4.2 — 2026-07-06

### Changed
- miHoYo game details now include a **controller note** (9 languages): the HoYo
  login screen is mouse-driven, so navigate it with keyboard/mouse and enable
  the controller layout in-game once logged in.

## 1.4.1 — 2026-07-06

### Fixed
- **miHoYo games no longer report "insufficient disk space" on immutable
  systems** (Bazzite/SteamOS). There the root `/` (composefs/ostree) is
  read-only with 0 bytes free and Wine maps `Z:` to `/`, so a game's in-game
  resource downloader that checks free space via `Z:` saw 0 free and refused
  to download — even with hundreds of GB free on `/var/home`. The launcher now
  sets up a Proton game drive (`s:`) pointing at the games folder: it exports
  `PROTON_SET_GAME_DRIVE=1` (the value must be exactly `1`; the previous
  `gamedrive` was a silent no-op) **and** `STEAM_COMPAT_LIBRARY_PATHS` (a
  parent of the install path — Proton skips the game drive without it, which
  Steam sets for real games but not for non-Steam shortcuts). The game then
  sees the real free space. Surfaced by Zenless Zone Zero; applies to all
  miHoYo games.

## 1.4.0 — 2026-07-06

### Added
- **Zenless Zone Zero (ZZZ) anti-cheat handled automatically.** ZZZ is not
  supported by jadeite; instead its global build runs on Proton with no
  anti-cheat bypass when the game's `config.ini` uses the Epic Games Store
  channel (`channel=1`, `sub_channel=3`, `cps=pcepic`). SkullKey now merges
  those keys into `config.ini` (preserving any other keys) at install and
  before every launch, so ZZZ starts on Proton out of the box. A recent Proton
  (GE-Proton recommended) is advised — the game details page says so. Community
  fix (jadeite issue #58 → notabug.org/Krock/dawn).

## 1.3.0 — 2026-07-06

### Added
- **Delta updates for miHoYo games.** A version bump now downloads only the
  *difference* between your installed version and the new one, instead of
  re-fetching every changed file in full. It uses HoYo's official sophon patch
  channel (`getPatchBuild`) and applies the per-file hdiff patches with
  `hpatchz` (HDiffPatch), auto-provisioned for your CPU architecture. For a
  Genshin version bump this is on the order of ~16 GB instead of ~74 GB.
  Fully additive and safe: any file that can't be patched (new file, a source
  file that doesn't match, or any error) automatically falls back to the
  normal chunk download, so the result is always a correct, verified install.

## 1.2.1 — 2026-07-06

### Changed
- **Store dependencies now auto-detect the OS.** The GOG (gogdl) and Amazon
  (nile) virtualenvs are built with the Python that works on the current OS:
  the Homebrew Python on Bazzite/SteamOS (whose atomic system Python lacks dev
  headers), or the system `python3` on Arch/CachyOS/Fedora/Debian (headers
  available). Bazzite behaviour is unchanged.
- `install-local.sh` derives the target user/home instead of hardcoding
  `/var/home/bazzite`, so the maintainer install script works off
  Fedora-atomic too.

## 1.2.0 — 2026-07-06

### Added
- **Multi-account** — every Steam account on the machine now has its own
  store space: Epic/GOG/Amazon logins, libraries, settings and Steam-shortcut
  mappings are per-account (`accounts/<accountid>/` in the plugin data dir),
  while installed game files stay shared on disk. The active account is
  resolved on every backend call (portable detection: `registry.vdf`
  ActiveUser, then `loginusers.vdf` MostRecent), so switching the Steam user
  takes effect immediately — no watcher, no restart. Existing logins are
  adopted by the account active at first run. Epic (legendary) is a flatpak
  that forces its XDG paths, so its per-account config is selected by
  atomically retargeting the `config/legendary` symlink.
- The daily games auto-update now iterates over **every account's** installed
  games (Epic/GOG/Amazon), not just the active one.

### Notes
- Repository made public — plugin auto-update (release-based) now works for
  everyone.

## 1.1.0 — 2026-07-06

### Renamed
- The plugin is now **SkullKey** (formerly SkeletonKey). The idempotent system
  migration in `setup-deploy-rights.sh` keeps every existing Steam shortcut
  working (compat symlinks for the old data and scripts paths). The QAM icon
  is now a skull.

### Added
- **miHoYo store** — live HoYoPlay catalog (Genshin, Honkai: Star Rail,
  Zenless Zone Zero, Honkai Impact 3rd), downloads on the official **sophon**
  chunk channel: zstd chunks over 8 parallel keep-alive streams, per-file md5
  registry so updates only fetch changed files, resume across reboots,
  composed Steam artwork (4 slots), **jadeite** auto-injection for the
  HI3/HSR anti-cheat, localized details in 9 languages.
- **Classics Reborn tab** — 39 curated open-source native ports and
  recompilations of classics (Zelda OoT/MM/TP, Mario 64 & Kart, Perfect Dark,
  Star Fox 64, Diablo, Fallout 1&2, Doom, Doom 3, Quake, C&C Generals +
  Zero Hour built from EA's released source, Morrowind, RollerCoaster
  Tycoon 2, Heroes III, Gothic II, Sonic Unleashed…), official GitHub release
  binaries only, three install kinds (AppImage / archive / **Flatpak
  bundle**), original-files instructions localized in 9 languages, daily
  silent auto-update.
- **Daily auto-update orchestrator** (`autoupdate_games.py`) covering every
  store: Epic, GOG, Amazon, miHoYo and the Classics.
- Media section: enriched localized descriptions for the 34 apps
  (`media_i18n.py`).

### Fixed
- Stale hero banner / double logo: opening a game page now re-applies the 4
  artwork slots from the disk cache and heals stale Steam shortcut IDs.
- Persistent download bar on every platform (shared GameDetailsItem).
- Store language detection in Game Mode (plugin_loader runs without LANG —
  `/etc/locale.conf` fallback).
- Audio crackle in the store launchers (`PULSE_LATENCY_MSEC`).

## 1.0.0 — 2026-07-03

First release of **SkullKey**, a fork of Junk-Store by Eben Bruyns (BSD-3-Clause).

### Added
- **GOG store** (free) — full library, login via system webview, install/update/repair through gogdl, Proton prefixes via UMU
- **Amazon Games store** (free) — full library, login via system webview, installs through nile
- **Media & apps sections** — four extra tabs (TV & Video, Music, Cloud Gaming, Apps & Tools) with 34 curated apps installable from Game Mode: streaming web apps (Netflix, Disney+, Prime Video, HBO Max…) via StreamingServiceLauncher, Flathub apps (Jellyfin, Kodi, Plex, Moonlight, chiaki-ng, Lutris, Bottles, RetroDECK…) and standalone AppImages. Each app gets generated Steam artwork (brand gradient + logo) and stays up to date automatically (daily flatpak update / AppImage re-download on new build)
- **Steam collections** — installed games are automatically grouped per store ("Epic", "GOG", "Amazon") in the Steam library
- **Native Steam artwork** — installed games automatically get Steam's official capsules/hero/logo (resolved by exact title match), with GOG's gamesdb art as fallback
- **Release-based auto-update** — silent background updates (with toggle) + manual check/install button in Settings
- **Interface in 9 languages** (EN/FR/DE/ES/IT/PT/NL/PL/RU), automatically following the console language
- New UI: colored per-store cards in the QAM, themed game pages, clean Settings page (Settings / Dependencies / Logs / About)

### Changed
- Complete rename and rebrand from the Junk-Store fork base
- Settings/About page fully rewritten and reorganized

### Removed
- Upstream News feed (RSS), achievements/easter eggs, custom-backend downloader, upstream funding links
