# SkullKey: Funktionen

[← Zurück zur README](README.de.md) · Die [englische Fassung](FEATURES.md) ist am aktuellsten.

**Große Ansicht** — Öffne SkullKey über das Steam-Hauptmenü oder wähle **Große Ansicht öffnen** im Schnellzugriff. Die Seitenleiste bietet dieselben Funktionen wie das Panel.

- 🎮 **100 % Gaming-Modus** — stöbern, anmelden, installieren und spielen, ohne den Desktop zu berühren
- 🏪 **Vier Stores, kostenlos** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) und **miHoYo/HoYoverse**
- ✨ **miHoYo-Store** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero und Honkai Impact 3rd, installiert über HoYoverses offiziellen *sophon*-Kanal: parallele Chunk-Downloads (~100 MB/s), Updates laden nur geänderte Dateien, Fortsetzen nach Neustart, Anti-Cheat automatisch geregelt (jadeite) für HI3/HSR
- 🩹 **miHoYo-Extras** — Delta-Updates (nur der Diff, ~4× kleiner), Sprachauswahl für die Vertonung, Integritäts-**Prüfung & Reparatur** und automatisch gehandhabter Zenless-Zone-Zero-Anti-Cheat
- 🏛️ **Classics Reborn** — 190+ native Ports & Rekompilierungen von Klassikern (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), installiert aus den offiziellen Releases jedes Projekts, mit klaren Anleitungen für deine Original-Spieldateien (9 Sprachen) — Es gilt die Lizenz des jeweiligen Projekts. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (über [Prism Launcher](https://prismlauncher.org), vorkonfiguriert: mit dem Microsoft-Konto anmelden und spielen), Bedrock Edition (über [mcpelauncher](https://mcpelauncher.readthedocs.io) von Flathub, native Controller-Unterstützung) und **Modrinth-Modpacks** als Ein-Klick-Steam-Verknüpfungen (Live-Suche, Version anpinnen oder tägliche Auto-Updates, automatische Welten-Backups vor jedem Versionswechsel)
- 🎯 **Battle.net & Ubisoft Connect** *(experimentell)* — die offiziellen Windows-Clients laufen jeweils in einem gemeinsamen Proton-Präfix: einmal anmelden, deine Spiele erscheinen in SkullKey, *Installieren* öffnet den Client auf der Seite des Spiels (ein Tastendruck zum Bestätigen), *Spielen* startet das Spiel direkt und schließt den Client beim Beenden
- 🟩 **Xbox** *(experimentell)* — Microsoft-Store-/Xbox-PC-Spiele ohne Xodus Nexus: gekaufte, Game Pass (während des Abos) und Free-to-play, inklusive DLC und Kampagnen, Steam-Sprache, tägliche Updates; Anmeldung im Spielmodus
- 🟦 **EA** — deine EA-Bibliothek über [Maxima](https://github.com/Starkka15/Maxima): Anmeldung im Gaming-Modus, Installation, Start über Proton, Cloud-Spielstände; die Spielsprache folgt Steam
- 💽 **Laufwerk bei der Installation wählen** — Systemlaufwerk, microSD, USB- oder interne Laufwerke (mit freiem Speicher und SSD/HDD), für Epic, GOG, Amazon, EA, miHoYo und Classics
- 💿 **Discs & Installer** — installiere Windows-Spiele von eigenen Disc-Images (ISO, BIN/CUE…), eingelegten CDs/DVDs/Blu-rays, Offline-Installern (GOG…) oder spielfertigen Ordnern, oder durchsuche einen Ordner wie Downloads: der Installer läuft im Gaming-Modus, SkullKey findet die Spieldatei und fügt sie mit Bildern zu Steam hinzu
- 👥 **Ein Store-Bereich pro Steam-Konto (Multi-Account)** — jeder Steam-Nutzer der Maschine hat eigene Epic/GOG/Amazon-Logins und Bibliotheken; der Wechsel des Steam-Kontos schaltet alles automatisch um (bestehende Logins bleiben beim beim ersten Start aktiven Konto)
- 📦 **Auto-Update der Spiele** — ein täglicher Hintergrund-Durchlauf hält alle installierten Spiele aktuell, in jedem Store und für jedes Konto
- 💾 **Spielstand-Backup & -Wiederherstellung** — sichere den Fortschritt eines Spiels von seiner Seite aus mit einer Aktion (via [ludusavi](https://github.com/mtkennerly/ludusavi), automatisch bereitgestellt) und stelle ihn bei Bedarf wieder her — Epic-, GOG- und Amazon-Spiele, Backups in `~/.local/share/skullkey-saves`
- 📺 **Medien & Apps** — zusätzliche Bereiche für TV & Video, Musik, Cloud-Gaming und Apps & Tools (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 kuratierte Apps), automatisch aktuell gehalten
- 🖼️ **Nativ aussehende Verknüpfungen** — installierte Spiele erhalten automatisch Steams offizielles Artwork (vertikale Kapsel, Hero, Logo), mit GOGs gamesdb als Fallback
- 📚 **Steam-Sammlungen** — installierte Spiele werden pro Shop („Epic", „GOG", „Amazon") in deiner Bibliothek gruppiert
- ⚙️ **Proton von Steam verwaltet** — Präfixe, Spieleinstellungen und FPS-Limits funktionieren genau wie bei Steam-Spielen
- 🔄 **Auto-Update** — neue Versionen installieren sich still im Hintergrund (in den Einstellungen abschaltbar)
- 🌐 **9 Sprachen** — die Oberfläche folgt automatisch der Konsolensprache (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Schnellzugriff** — farbige Shop-Karten im QAM, optionale L3+R3-Verknüpfung zum Öffnen des Shops von überall
- 🐧 **Kompatibilität** — wir arbeiten aktiv daran, jedes OS zu unterstützen, das Steam im Gaming Mode / Big Picture ausführen kann (derzeit Linux): portable Erkennung, keine distributionsspezifischen Annahmen Hinweise pro Distribution: [docs/OS-NOTES.md](OS-NOTES.md).

## Verwendung

1. Öffne das Schnellzugriffsmenü (…) → SkullKey
2. Wähle eine Shop-Karte (Epic / GOG / Amazon) und melde dich an
3. Installiere ein Spiel — es landet mit Artwork in deiner Steam-Bibliothek, in einer Sammlung pro Shop
4. Spielen!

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
