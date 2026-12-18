# SkullKey: Funcionalidades

[← Voltar ao README](README.pt.md) · A [versão em inglês](FEATURES.md) é a mais atualizada.

**Vista ampliada** — Abre SkullKey no menu principal do Steam ou escolhe **Abrir vista ampliada** no painel de acesso rápido. A barra lateral dá acesso às mesmas funções do painel.

- 🎮 **100% modo de jogo** — explora, inicia sessão, instala e joga sem tocar na secretária
- 🏪 **Quatro lojas, grátis** — Epic Games ([Legendary](https://github.com/derrod/legendary)), GOG ([gogdl](https://github.com/Heroic-Games-Launcher/heroic-gogdl)), Amazon Games ([nile](https://github.com/imLinguin/nile)) e **miHoYo/HoYoverse**
- ✨ **Loja miHoYo** — Genshin Impact, Honkai: Star Rail, Zenless Zone Zero e Honkai Impact 3rd, instalados a partir do canal oficial *sophon* da HoYoverse: downloads por chunks em paralelo (~100 MB/s), atualizações que só transferem os ficheiros alterados, retoma após reinício, anti-cheat gerido automaticamente (jadeite) para HI3/HSR
- 🩹 **Extras miHoYo** — atualizações delta (só o diff, ~4× menores), seletor de idioma de dublagem, **verificação e reparação** de integridade, e anti-cheat de Zenless Zone Zero tratado automaticamente
- 🏛️ **Classics Reborn** — 190+ ports nativos e recompilações de clássicos (Zelda, Mario 64, Perfect Dark, Diablo, Fallout, Doom, C&C Generals, Morrowind, Sonic Unleashed, Unreal Tournament, Freespace 2, LEGO Island, Animal Crossing, P.T., inFAMOUS 2, The House of the Dead III…), instalados a partir das releases oficiais de cada projeto, com instruções claras para os seus ficheiros de jogo originais (9 línguas) — Aplica-se a licença de cada projeto. [2026-12](PORTS-DECEMBER-2026.md)
- ⛏️ **Minecraft** — Java Edition (através do [Prism Launcher](https://prismlauncher.org), pré-configurado: inicie sessão com a sua conta Microsoft e jogue), Bedrock Edition (através do [mcpelauncher](https://mcpelauncher.readthedocs.io) do Flathub, comando nativo) e **modpacks do Modrinth** como atalhos Steam num clique (pesquisa ao vivo, versão fixável ou atualizações automáticas diárias, cópia automática dos mundos antes de cada mudança de versão)
- 🎯 **Battle.net e Ubisoft Connect** *(experimental)* — os clientes oficiais de Windows correm cada um num prefixo Proton partilhado: inicia sessão uma vez, os teus jogos aparecem no SkullKey, *Instalar* abre o cliente na página do jogo (um toque para confirmar), *Jogar* inicia o jogo diretamente e fecha o cliente quando sais
- 🟩 **Xbox** *(experimental)* — jogos de PC da Microsoft Store / Xbox sem Xodus Nexus: comprados, Game Pass (com subscrição) e gratuitos, com DLC e campanhas, idioma do Steam, atualizações diárias; início de sessão no modo Jogo
- 🟦 **EA** — a sua biblioteca EA através do [Maxima](https://github.com/Starkka15/Maxima): login no modo Jogo, instalação, jogo via Proton, saves na nuvem; o idioma do jogo segue o do Steam
- 💽 **Escolha o disco ao instalar** — disco do sistema, microSD, discos USB ou internos (com espaço livre e SSD/HDD), para Epic, GOG, Amazon, EA, miHoYo e Classics
- 💿 **Discos e instaladores** — instale jogos Windows a partir das suas imagens de disco (ISO, BIN/CUE…), CD/DVD/Blu-ray inseridos, instaladores offline (GOG…) ou pastas prontas a jogar, ou analise uma pasta como Transferências: o instalador corre no modo Jogo, o SkullKey encontra o executável do jogo e adiciona-o ao Steam com as imagens
- 👥 **Um espaço de lojas por conta Steam (multi-conta)** — cada utilizador Steam da máquina tem os seus próprios logins e bibliotecas Epic/GOG/Amazon; mudar de conta Steam muda tudo automaticamente (os logins existentes ficam com a conta ativa na primeira utilização)
- 📦 **Atualização automática dos jogos** — uma passagem diária em segundo plano mantém todos os jogos instalados atualizados, em todas as lojas e para todas as contas
- 💾 **Backup e restauração de saves** — faça backup do progresso de um jogo pela página dele com uma ação (via [ludusavi](https://github.com/mtkennerly/ludusavi), provisionado automaticamente) e restaure quando quiser — jogos Epic, GOG e Amazon, backups em `~/.local/share/skullkey-saves`
- 📺 **Media e apps** — secções extra de TV e Vídeo, Música, Jogo na nuvem e Apps e ferramentas (Netflix, Jellyfin, Kodi, Moonlight, Lutris… 34 apps selecionadas), mantidas atualizadas automaticamente
- 🖼️ **Atalhos com aspeto nativo** — os jogos instalados recebem automaticamente o artwork oficial da Steam (cápsula vertical, hero, logo), com a gamesdb da GOG como recurso
- 📚 **Coleções Steam** — os jogos instalados são agrupados por loja («Epic», «GOG», «Amazon») na tua biblioteca
- ⚙️ **Proton gerido pela Steam** — prefixos, definições por jogo e limites de FPS funcionam exatamente como nos jogos Steam
- 🔄 **Atualização automática** — as novas versões instalam-se silenciosamente em segundo plano (desativável nas Definições)
- 🌐 **9 idiomas** — a interface segue automaticamente o idioma da consola (EN/FR/DE/ES/IT/PT/NL/PL/RU)
- 🕹️ **Acesso rápido** — cartões coloridos por loja no QAM, atalho opcional L3+R3 para abrir a loja em qualquer lugar
- 🐧 **Compatibilidade** — trabalhamos ativamente para suportar todos os SO capazes de executar o Steam em modo de jogo / Big Picture (Linux por agora): deteção portátil, sem suposições específicas de distribuição Notas por distribuição: [docs/OS-NOTES.md](OS-NOTES.md).

## Utilização

1. Abre o menu de acesso rápido (…) → SkullKey
2. Escolhe um cartão de loja (Epic / GOG / Amazon) e inicia sessão
3. Instala um jogo — chega à tua biblioteca Steam com o seu artwork, numa coleção por loja
4. Joga!

## 📸 Capturas de ecrã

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
