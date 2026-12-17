# 🗝️ SkullKey

<!-- expanded-navigation -->
**Vista estesa** — Apri SkullKey dal menu principale di Steam oppure scegli **Apri vista estesa** nel pannello di accesso rapido. La barra laterale offre le stesse funzioni del pannello.


**Novità della v1.15.1:** le notifiche sulle opzioni di avvio aprono la pagina del gioco nella libreria Steam; gli errori di aggiornamento aprono la pagina Informazioni/Aggiornamento di SkullKey.

> 🌐 [EN](../README.md) · [FR](README.fr.md) · [DE](README.de.md) · [ES](README.es.md) · [IT](README.it.md) · [PT](README.pt.md) · [NL](README.nl.md) · [PL](README.pl.md) · [RU](README.ru.md)

**La chiave che apre tutti i negozi.** Gioca alle tue librerie Epic Games, GOG e Amazon Games direttamente dalla modalità gioco su SteamOS / Bazzite: accesso, installazione, avvio. Senza mai passare dalla modalità desktop.

## Funzionalità

- 🎮 **100% modalità gioco** — sfoglia, accedi, installa e gioca senza toccare il desktop
- 🏪 **Quattro store, gratis** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) e **miHoYo/HoYoverse**
- ✨ **Store miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero e Honkai Impact 3rd, installati dal canale ufficiale *sophon* di HoYoverse: download a chunk in parallelo (~100 MB/s), aggiornamenti che scaricano solo i file modificati, ripresa dopo il riavvio, anti-cheat gestito automaticamente (jadeite) per HI3/HSR
- 🩹 **Extra miHoYo** — aggiornamenti delta (solo il diff, ~4× più piccoli), selettore lingua del doppiaggio, **verifica e riparazione** dell'integrità, e anti-cheat di Zenless Zone Zero gestito automaticamente
- 🏛️ **Classics Reborn** — 180+ port nativi e ricompilazioni di classici (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), installati dalle release ufficiali di ogni progetto, con istruzioni chiare per i tuoi file di gioco originali (9 lingue) — Si applica la licenza di ciascun progetto. [2026-12](PORTS-DECEMBER-2026.md)

Novità in v1.18.0: 82 classici in più (oltre 150 in totale: Metroid Prime, Silent Hill, GoldenEye, Super Mario Sunshine, Dead Rising 2, The Legend of Dragoon…), un pulsante Aggiorna quando esce una nuova versione e i giochi EA nella tua lingua.
- ⛏️ **Minecraft** — Java Edition (tramite [Prism Launcher](https://prismlauncher.org), preconfigurato: accedi con il tuo account Microsoft e gioca), Bedrock Edition (tramite [mcpelauncher](https://mcpelauncher.readthedocs.io) da Flathub, controller nativo) e **modpack Modrinth** come scorciatoie Steam in un clic (ricerca live, versione bloccabile o aggiornamenti automatici quotidiani, backup automatico dei mondi prima di ogni cambio di versione)
- 🎯 **Battle.net e Ubisoft Connect** *(sperimentale)* — i client Windows ufficiali girano ciascuno in un prefisso Proton condiviso: accedi una volta, i tuoi giochi compaiono in SkullKey, *Installa* apre il client sulla pagina del gioco (una pressione per confermare), *Gioca* avvia direttamente il gioco e chiude il client quando esci
- 🟩 **Xbox** *(sperimentale)* — giochi PC del Microsoft Store / Xbox senza Xodus Nexus: acquistati, Game Pass (con abbonamento) e gratuiti, DLC e campagne inclusi, lingua di Steam, aggiornamenti giornalieri; accesso dalla modalità Gioco
- 🟦 **EA** — la tua libreria EA tramite [Maxima](https://github.com/Starkka15/Maxima): accesso dalla modalità Gioco, installazione, avvio con Proton, salvataggi cloud; la lingua del gioco segue quella di Steam
- 💽 **Scegli il disco all'installazione** — disco di sistema, microSD, dischi USB o interni (con spazio libero e SSD/HDD), per Epic, GOG, Amazon, EA, miHoYo e Classics
- 💿 **Dischi e installer** — installa giochi Windows dalle tue immagini disco (ISO, BIN/CUE…), CD/DVD/Blu-ray inseriti, installer offline (GOG…) o cartelle pronte da giocare, oppure analizza una cartella come Download: l'installer gira in modalità Gioco, SkullKey trova l'eseguibile del gioco e lo aggiunge a Steam con le sue immagini
- 👥 **Uno spazio store per account Steam (multi-account)** — ogni utente Steam della macchina ha i propri login e librerie Epic/GOG/Amazon; cambiare account Steam cambia tutto automaticamente (i login esistenti restano all'account attivo al primo uso)
- 📦 **Aggiornamento automatico dei giochi** — un passaggio quotidiano in background tiene aggiornati tutti i giochi installati, su ogni store e per ogni account
- 💾 **Backup e ripristino dei salvataggi** — salva i progressi di un gioco dalla sua pagina con un'azione (via [ludusavi](https://github.com/mtkennerly/ludusavi), fornito automaticamente) e ripristinali su richiesta — giochi Epic, GOG e Amazon, backup in `~/.local/share/skullkey-saves`
- 📺 **Media e app** — sezioni extra per TV e Video, Musica, Cloud gaming e App e strumenti (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 app selezionate), mantenute aggiornate automaticamente
- 🖼️ **Collegamenti dall'aspetto nativo** — i giochi installati ricevono automaticamente l'artwork ufficiale di Steam (capsula verticale, hero, logo), con la gamesdb di GOG come riserva
- 📚 **Collezioni Steam** — i giochi installati vengono raggruppati per negozio («Epic», «GOG», «Amazon») nella tua libreria
- ⚙️ **Proton gestito da Steam** — prefissi, impostazioni per gioco e limiti FPS funzionano esattamente come per i giochi Steam
- 🔄 **Aggiornamento automatico** — le nuove versioni si installano silenziosamente in background (disattivabile nelle Impostazioni)
- 🌐 **9 lingue** — l'interfaccia segue automaticamente la lingua della console (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Accesso rapido** — schede colorate per negozio nel QAM, scorciatoia opzionale L3+R3 per aprire il negozio ovunque
- 🐧 **Compatibilità** — lavoriamo attivamente per supportare ogni OS in grado di eseguire Steam in modalità gioco / Big Picture (Linux per ora): rilevamento portabile, nessuna assunzione specifica di distribuzione Note per distribuzione: [docs/OS-NOTES.md](OS-NOTES.md).

## 📸 Screenshot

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

## Installazione

Via Decky Loader, senza passare dal desktop:

1. Installate [Decky Loader](https://decky.xyz/)
2. Attivate la **modalità sviluppatore** nelle impostazioni generali di Decky
3. Impostazioni Decky → **Sviluppatore** → *Installa plugin da URL*:
   `https://github.com/Necrosiak/SkullKey/releases/latest/download/SkullKey.zip`
   > ⚠️ Da Decky Loader 3.3 qui compare un avviso di *installazione di plugin di terze parti*, perché il plugin non proviene dal Decky Store. È normale: attendi 5 secondi e conferma. Compare una sola volta, poi gli aggiornamenti si installano da soli.

Oppure compilate dai sorgenti:

```bash
pnpm install && pnpm run build
sudo bash install-local.sh
```

Poi apri il plugin e installa le dipendenze dei negozi da **Impostazioni → Dipendenze**.

## Utilizzo

1. Apri il menu di accesso rapido (…) → SkullKey
2. Scegli una scheda negozio (Epic / GOG / Amazon) e accedi
3. Installa un gioco: arriverà nella tua libreria Steam con il suo artwork, in una collezione per negozio
4. Gioca!

## 🐛 Issue e idee — non esitate!

Un bug, qualcosa che si inceppa, un comportamento strano sulla vostra
distribuzione? Un'idea? **Aprite una
[issue](https://github.com/Necrosiak/SkullKey/issues)** — ogni segnalazione
orienta direttamente ciò che verrà costruito dopo, e nessuna segnalazione è
troppo piccola. Per aiutarci a correggere in fretta, includete se possibile:

- distribuzione e versione (Bazzite 42, CachyOS, Ubuntu 24.04…) e come gira Steam (modalità gioco / Big Picture / desktop)
- la versione del plugin (Impostazioni → Informazioni) e lo store/scheda coinvolto
- cosa avete fatto, cosa vi aspettavate, cosa è successo invece
- i log: `~/homebrew/logs/SkullKey/` (problemi di dipendenze: `ensure_deps.log`)

Le richieste di funzionalità e i «funziona!» su configurazioni insolite
valgono altrettanto — ci dicono cosa supportare dopo.

## Riconoscimenti

SkullKey è un fork di [Junk-Store](https://github.com/ebenbruyns/junkstore) di **Eben Bruyns** (BSD-3-Clause): grazie per le solide fondamenta. Motori dei negozi: [Legendary](https://github.com/derrod/legendary), [heroic-gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl) e [nile](https://github.com/imLinguin/nile). EA: [Maxima](https://github.com/Starkka15/Maxima) (GPL-3.0, fork of [ArmchairDevelopers/Maxima](https://github.com/ArmchairDevelopers/Maxima)).

Progetto comunitario indipendente, non affiliato a Junk-Store, Valve, Epic Games, GOG o Amazon.

## Licenza

BSD-3-Clause — vedi [LICENSE](../LICENSE).

## Nota sull'IA

L'IA (Claude di Anthropic e Codex di OpenAI) è stata usata nella realizzazione di questo progetto: per reverse engineering, sviluppo e documentazione. **Non** per grafica o scrittura creativa. Tutto ciò che viene pubblicato è riletto da un umano, e il risultato resta sotto la mia responsabilità. Se la cosa ti dà fastidio, ora lo sai.

## Sostieni lo sviluppo

Se questo progetto ti è utile, puoi sostenere il suo sviluppo continuo su [Ko-fi](https://ko-fi.com/nekyron).

[![Sostienimi su Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/nekyron)
