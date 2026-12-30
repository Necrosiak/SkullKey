# Credits

SkullKey is a fork of [Junk-Store](https://github.com/ebenbruyns/junkstore) by **Eben Bruyns** (BSD-3-Clause) — thanks for the solid foundations. Store engines by the [Legendary](https://github.com/derrod/legendary), [heroic-gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl) and [nile](https://github.com/imLinguin/nile) projects, and EA support by [Maxima](https://github.com/Starkka15/Maxima) (GPL-3.0, fork of [ArmchairDevelopers/Maxima](https://github.com/ArmchairDevelopers/Maxima)), rebuilt with a small language patch (source in [`maxima-patches/`](maxima-patches/)) and verified by checksum. Xbox support by the [Xodus](https://github.com/xodus-gaming) engine, as maintained in [Nexus backend](https://github.com/domsvoboda/nexus-backend) (GPL-3.0), and code adapted from [Xodus Nexus](https://github.com/domsvoboda/xodus-nexus) (MIT); the engine is built from the official source with the upstream file key-chain option (recipe in [`xodus-engine/`](xodus-engine/)) and verified by checksum. Anti-cheat data from [AreWeAntiCheatYet](https://github.com/AreWeAntiCheatYet/AreWeAntiCheatYet) (MIT).

This is an independent community project, not affiliated with Junk-Store, Valve, Epic Games, GOG or Amazon.

# Community bug hunters

People who reported, diagnosed or helped fix bugs in SkullKey — thank you!

A report that says *what* broke is useful. The entries below went further: the
detail that ruled out the obvious explanation, the environment nobody had
tested on, the insistence that something was still broken after a fix that was
not quite right.

If you reported something and are not listed here, that is an oversight —
please say so on an [issue](https://github.com/Necrosiak/SkullKey/issues).

---

### [@bastiHST90](https://github.com/bastiHST90)

- Reported on Steamcord, and it turned out to apply here too: the update button
  that wrote the new files and never loaded them, with the follow-up edit that
  made the diagnosis — after a reboot he *was* on the latest build
  ([Steamcord #52](https://github.com/Necrosiak/Steamcord/issues/52), fixed in
  v1.12.6)
- Epic and GOG login impossible on a stock Steam Deck, with the detail that
  mattered: the suggested `pacman` command fails on SteamOS's read-only system.
  It led to logging in through Steam's own browser, plus the missing Ubisoft
  artwork, the untranslated error title and the way to remove the client
  ([#4](https://github.com/Necrosiak/SkullKey/issues/4), fixed in v1.14.0)
- The request for a custom Proton prefix location, to keep non-Steam games
  out of Steam's `compatdata` ([#5](https://github.com/Necrosiak/SkullKey/issues/5),
  added in v1.15.0)
- EA login failing on a stock Steam Deck, with the log that showed where it
  stopped ([#9](https://github.com/Necrosiak/SkullKey/issues/9), fixed in v1.18.1)
- The idea of bringing Xodus Nexus to SkullKey
  ([#11](https://github.com/Necrosiak/SkullKey/issues/11), Xbox tab added in v1.20.0)

### [@arsaban](https://github.com/arsaban)

- The Battle.net sign-in on stock SteamOS, with the logs that showed the cause
  ([#15](https://github.com/Necrosiak/SkullKey/issues/15), v1.22.2)
- The Genshin Impact mod-loading request, and the testing that mapped out what
  SkullKey could and could not reasonably do about third-party mod loaders
  ([#1](https://github.com/Necrosiak/SkullKey/issues/1))

### [@tobal37](https://github.com/tobal37)

- Store authentication failing on CachyOS: the report that surfaced two separate
  causes — store logins that could not complete without a terminal, and `gogdl`
  failing to build its native extension on Python 3.14, which broke GOG
  provisioning outright while the ensure task still reported success
  ([#3](https://github.com/Necrosiak/SkullKey/issues/3), fixed in v1.12.1 and
  v1.12.2)
- Then the diagnostic run that settled the rest of it: his output showed the
  account space resolving to `65830022` while `legendary` answered
  `<not logged in>`, and the follow-up search located the stranded `user.json`
  in the runtime root — which is what exposed the login helpers writing outside
  the account space they are read from, on all three stores
  ([#3](https://github.com/Necrosiak/SkullKey/issues/3), fixed in v1.12.3)

### [@zavaro](https://github.com/zavaro)

- EA login failing immediately on Steam Machine, with a follow-up log and
  details that helped investigate the Steam-browser startup regression
  ([#9](https://github.com/Necrosiak/SkullKey/issues/9), fix in v1.18.2;
  SteamOS testing still needed)
- The EA request, pointing at Maxima and at the fork with the non-interactive
  install commands that made an in-Game-Mode EA store possible
  ([#6](https://github.com/Necrosiak/SkullKey/issues/6), added in v1.17.0)
- The diagnostics that showed EA installs stopping at 99 %
  ([#10](https://github.com/Necrosiak/SkullKey/issues/10), v1.21.1 and v1.21.2)
- The fix for the menu that no longer opened in 1.21.1
  ([#13](https://github.com/Necrosiak/SkullKey/pull/13), v1.21.2)

### [@numeraltrace](https://github.com/numeraltrace)

- The idea of one frame for the expanded view of every plugin
  ([Steamcord #146](https://github.com/Necrosiak/Steamcord/issues/146), v1.23.0)
- The three security reviews behind 1.23.2, 1.24.1 and 1.25.0
  ([#17](https://github.com/Necrosiak/SkullKey/issues/17))
- ProtonPlus, LocalSend and FSearch in Apps & tools
  ([#16](https://github.com/Necrosiak/SkullKey/issues/16), v1.24.0)
- The logs saved in one click ([#18](https://github.com/Necrosiak/SkullKey/issues/18), v1.26.0)
- Everything in the expanded view, and the line before the settings
  ([#18](https://github.com/Necrosiak/SkullKey/issues/18), v1.25.0)
