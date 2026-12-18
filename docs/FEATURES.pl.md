# SkullKey: Funkcje

[← Powrót do README](README.pl.md) · [Wersja angielska](FEATURES.md) jest najbardziej aktualna.

**Widok rozszerzony** — Otwórz SkullKey z głównego menu Steam lub wybierz **Otwórz widok rozszerzony** w panelu szybkiego dostępu. Pasek boczny udostępnia te same funkcje co panel.

- 🎮 **100% tryb gry** — przeglądaj, loguj się, instaluj i graj bez dotykania pulpitu
- 🏪 **Cztery sklepy, za darmo** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) i **miHoYo/HoYoverse**
- ✨ **Sklep miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero i Honkai Impact 3rd, instalowane z oficjalnego kanału *sophon* HoYoverse: równoległe pobieranie chunków (~100 MB/s), aktualizacje pobierające tylko zmienione pliki, wznawianie po restarcie, anty-cheat obsłużony automatycznie (jadeite) dla HI3/HSR
- 🩹 **Dodatki miHoYo** — aktualizacje delta (tylko różnica, ~4× mniejsze), wybór języka dubbingu, **weryfikacja i naprawa** integralności oraz automatycznie obsłużony anti-cheat Zenless Zone Zero
- 🏛️ **Classics Reborn** — 190+ natywnych portów i rekompilacji klasyków (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), instalowanych z oficjalnych wydań każdego projektu, z jasnymi instrukcjami dla twoich oryginalnych plików gry (9 języków) — Obowiązuje licencja każdego projektu. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (przez [Prism Launcher](https://prismlauncher.org), wstępnie skonfigurowany: zaloguj się kontem Microsoft i graj), Bedrock Edition (przez [mcpelauncher](https://mcpelauncher.readthedocs.io) z Flathub, natywna obsługa pada) oraz **modpacki z Modrinth** jako skróty Steam za jednym kliknięciem (wyszukiwanie na żywo, przypinanie wersji lub codzienne auto-aktualizacje, automatyczne kopie światów przed każdą zmianą wersji)
- 🎯 **Battle.net i Ubisoft Connect** *(eksperymentalne)* — oficjalne klienty Windows działają każdy we wspólnym prefiksie Protona: logujesz się raz, twoje gry pojawiają się w SkullKey, *Zainstaluj* otwiera klienta na stronie gry (jedno naciśnięcie, by potwierdzić), *Graj* uruchamia grę bezpośrednio i zamyka klienta po wyjściu
- 🟩 **Xbox** *(eksperymentalne)* — gry PC z Microsoft Store / Xbox bez Xodus Nexus: kupione, Game Pass (z subskrypcją) i darmowe, z DLC i kampaniami, język Steam, codzienne aktualizacje; logowanie z trybu gry
- 🟦 **EA** — twoja biblioteka EA przez [Maxima](https://github.com/Starkka15/Maxima): logowanie w trybie gry, instalacja, uruchamianie przez Proton, zapisy w chmurze; język gry jest taki jak w Steam
- 💽 **Wybór dysku przy instalacji** — dysk systemowy, microSD, dyski USB lub wewnętrzne (z wolnym miejscem i SSD/HDD), dla Epic, GOG, Amazon, EA, miHoYo i Classics
- 💿 **Płyty i instalatory** — instaluj gry na Windows z własnych obrazów płyt (ISO, BIN/CUE…), włożonych płyt CD/DVD/Blu-ray, instalatorów offline (GOG…) lub folderów gotowych do gry, albo przeszukaj folder, np. Pobrane: instalator działa w trybie gry, SkullKey znajduje plik wykonywalny gry i dodaje go do Steam z grafikami
- 👥 **Osobna przestrzeń sklepów na konto Steam (multi-konto)** — każdy użytkownik Steam na maszynie ma własne loginy i biblioteki Epic/GOG/Amazon; zmiana konta Steam przełącza wszystko automatycznie (istniejące loginy zostają przy koncie aktywnym przy pierwszym użyciu)
- 📦 **Automatyczna aktualizacja gier** — codzienny przebieg w tle utrzymuje wszystkie zainstalowane gry w aktualnej wersji, w każdym sklepie i dla każdego konta
- 💾 **Kopia zapasowa i przywracanie zapisów** — zrób kopię postępów gry z jej strony jedną akcją (przez [ludusavi](https://github.com/mtkennerly/ludusavi), instalowane automatycznie) i przywróć na żądanie — gry Epic, GOG i Amazon, kopie w `~/.local/share/skullkey-saves`
- 📺 **Media i aplikacje** — dodatkowe sekcje TV i wideo, Muzyka, Granie w chmurze oraz Aplikacje i narzędzia (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 wybrane aplikacje), automatycznie aktualizowane
- 🖼️ **Natywnie wyglądające skróty** — zainstalowane gry automatycznie otrzymują oficjalne grafiki Steam (pionowa kapsuła, hero, logo), z gamesdb GOG jako zapasem
- 📚 **Kolekcje Steam** — zainstalowane gry są grupowane według sklepu („Epic", „GOG", „Amazon") w twojej bibliotece
- ⚙️ **Proton zarządzany przez Steam** — prefiksy, ustawienia gier i limity FPS działają dokładnie jak w grach Steam
- 🔄 **Automatyczne aktualizacje** — nowe wersje instalują się cicho w tle (można wyłączyć w Ustawieniach)
- 🌐 **9 języków** — interfejs automatycznie podąża za językiem konsoli (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Szybki dostęp** — kolorowe karty sklepów w QAM, opcjonalny skrót L3+R3 do otwierania sklepu w dowolnym miejscu
- 🐧 **Kompatybilność** — aktywnie pracujemy nad wsparciem każdego systemu zdolnego uruchomić Steam w trybie gry / Big Picture (na razie Linux): przenośna detekcja, brak założeń specyficznych dla dystrybucji Notatki dla dystrybucji: [docs/OS-NOTES.md](OS-NOTES.md).

## Użytkowanie

1. Otwórz menu szybkiego dostępu (…) → SkullKey
2. Wybierz kartę sklepu (Epic / GOG / Amazon) i zaloguj się
3. Zainstaluj grę — trafi do twojej biblioteki Steam z grafikami, w kolekcji sklepu
4. Graj!

## 📸 Zrzuty ekranu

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
