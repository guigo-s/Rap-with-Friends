# Créditos

## Smoke 'Em Out Struggle / Garcello

Correspondência de dificuldade no RWF: Fácil usa o JSON Normal do mod; Normal usa o JSON Hard. Cópias dos seis JSON e hashes estão em `charts/source-fnf` e nos mapas convertidos. A interface é redesenhada em Pygame com inspiração no FNF, sem reutilizar logotipo, fonte Alphabet ou sprites de menu do jogo original.

- **Música:** atsuover.
- **Mod e personagem Garcello:** atsuover e Rageminer.
- **Faixas:** Headache, Nerves e Release, dos três MP3 fornecidos pelo responsável deste projeto. Foram convertidos para OGG para utilização no jogo; a música mantém a mistura com as vozes dos dois lados.
- **Mapas de notas:** adaptados do formato FNF a partir de [Whittyexexd/Garcello-Mod](https://github.com/Whittyexexd/Garcello-Mod/tree/main/assets/preload/data). Os tempos absolutos, lados e durações das notas são preservados; cabeças duplicadas no mesmo instante/lado/direção são unificadas.

As músicas e os mapas do mod pertencem aos respetivos autores e **não estão abrangidos pela licença MIT deste projeto**. Os MP3 originais não são necessários no computador do jogador: os OGG estão incluídos no projeto.

## Rap with Friends

Fontes incluídas: Noto Sans e Noto Sans Display, Google, sob SIL Open Font License 1.1 (licença em `assets/fonts/OFL.txt`). Frames de erro da jogadora: gerados com assistência de IA a partir das referências da artista e ajustados conforme as orientações do responsável do projeto; dois frames por direção com efeito de nervosismo azul.

Instrumental do lobby: composição procedural original de 102 BPM, com bateria funk/hip-hop, baixo sincopado, órgão e lead sintetizados pelo projeto, sem samples externos. Gerador em `rapfriends/audio.py`; áudio Vorbis em `assets/music/lobby.ogg`. Sons dos botões e splashes são também gerados pelo código. A plateia é animada pelo renderer a partir das duas artes da artista, sem alterar os JPG originais.

Cenários do parque com e sem plateia: artista da equipa da escola. Os dois JPG originais estão preservados em `assets/stages`; todos os direitos das artes permanecem com a artista. O jogo ajusta apenas o enquadramento durante a renderização, sem deformar os desenhos.

Jogadora: idle com um frame e quatro poses de canto com dois frames cada, geradas e ajustadas com assistência de IA a partir do desenho de corpo e dos ícones fornecidos pela artista, seguindo as correções do responsável do projeto. As referências originais permanecem da artista; os PNG estão em `assets/characters/player`. O adversário usa as cinco poses do primeiro design aprovado pelo responsável, preparadas com assistência de IA a partir do corpo e dos ícones da artista. Os PNGs estão em `assets/characters/opponent`; os três ícones em `assets/ui/opponent-*.png`. A autoria do design original permanece com a artista.

Setas amarelo/roxo/azul/vermelho e rosto do jogador com olhos em espiral: arte fornecida pela artista da equipa da escola. Os JPG originais são preservados em `assets/ui`; a autoria e os direitos destas artes continuam a pertencer à artista.

Código Python, cenário desenhado pelo programa e instrumental do menu: conteúdo original deste projeto, sob a licença MIT em `LICENSE`. A antiga faixa Primeiro encontro foi removida do catálogo, dos assets e do gerador.

Os desenhos provisórios não são os sprites do Garcello ou do Boyfriend. As pastas `assets/characters/opponent` e `assets/characters/player` continuam disponíveis para integrar a arte da equipa da escola.

## Faixas adicionais

Madness (Rozebud), Expurgation (JADS), Foolhardy (Rozebud) e as faixas It's-a-Me e Powerdown da equipa de Mario's Madness V2 pertencem aos respetivos autores e não integram a licença MIT do código. Instrumental e vozes foram misturados, convertidos para Vorbis mono e incluídos no pacote; não são necessárias ferramentas extras para jogar.

Fontes dos arquivos e mapas, fixadas por revisão no gerador `tools/prepare_bonus.py`:

- Tricky: [FirePlayz132/FnfVsTricky](https://github.com/FirePlayz132/FnfVsTricky/tree/249debe8d0beedde235e64d434b76a4407f12991), port do mod da equipa Banbuds, Rozebud, Kade e JADS.
- Vs. Zardy / Foolhardy: [0AceSpades0/FnfZardyEngine](https://github.com/0AceSpades0/FnfZardyEngine/tree/2daff64fae4d0a40a93940ed31c0e6581d9fb020).
- Powerdown: [Meloomazy/Marios-Madness-Psych-Folder-Port](https://github.com/Meloomazy/Marios-Madness-Psych-Folder-Port/tree/43991b4dffbaa413a2b35e3d7a95d05cecc0e95f).
- It's-a-Me: [Tsaku53/Mario-Madness-V2-Codename-port](https://github.com/Tsaku53/Mario-Madness-V2-Codename-port/tree/1d0b7703dfa39c78e1da05a547808c2b17956dd1).

As notas de canto, lados e sustains mantêm os tempos absolutos das fontes. Notas especiais de dano/veneno foram removidas; scripts, cinematics e mecânicas próprias dos mods não são reproduzidos. Madness inclui Normal e Hard; as restantes faixas usam o único mapa selecionado, sem redução automática das notas no modo Fácil. Os JSON originais estão em `charts/source-bonus`.

Ícones da jogadora: três estados redesenhados com assistência de IA a partir das referências da artista e do sprite aprovado, preservando cabelo castanho/azul, olhos sem esclera branca e sinais de nervosismo azuis. PNGs em `assets/ui/player-*.png`; o JPG original da artista permanece preservado.

Tela de game over: pose de derrota da jogadora gerada com assistência de IA a partir do sprite e da reação azul aprovados, preservando o design da artista. Coração partido, layout, confetes e sons de derrota, retry e vitória são originais do projeto, com inspiração de interface no FNF. Os sons são sintetizados em `rapfriends/audio.py`; não foram copiados do jogo original.

Fontes decorativas: **Onstreet**, wepfont.com, versão gratuita pessoal do DaFont; **STREET demo**, fontsandfashion, demo pessoal do DaFont. Arquivos preservados sem alteração. Créditos, origens e limitações em `assets/fonts/FONTES-TERCEIROS.md`; não são cobertas pela licença MIT do código. Noto continua responsável por texto corrido, números e glifos ausentes.


## Novas faixas adicionais — 27/10/2026

- **Come Along With Me** — Awe e equipe Pibby: Apocalypse. Áudio instrumental e vozes, mapa original de quatro direções: [repositório Pibby-Apocalypse/Pibby-Apocalypse-Demo](https://github.com/Pibby-Apocalypse/Pibby-Apocalypse-Demo/tree/2117a35f3b45e676602ba67b7f4dce8ca70d0e55). Os tempos, lados e sustains são preservados; notas Glitch usam julgamento normal no RWF, sem efeitos especiais de corrupção do mod.
- **Silly Billy** — Churgney Gurgney, Ironik, duccly, SPACENAUTICA e honkish, equipe Hit Single. Gravações e mapa do port [supremebabyman/silly-billy-fnf](https://github.com/supremebabyman/silly-billy-fnf/tree/d9976359ea6ecf7bc74a2a0b80e8a90c9ed40cd2). Áudio completo com as vozes; eventos de câmera, animações especiais da parte cantada e mecânicas de drenagem de vida não são reproduzidos. Tempos, lados e sustains do mapa permanecem iguais.
- **Fly of Beelzebub** — DM DOKURO, trilha de Terraria Calamity. Mapas Classic e Expert publicados por **MCXopjesh**, com Expert de **T0a5t3r**, no [conjunto 2130847 do osu!mania](https://osu.ppy.sh/beatmapsets/2130847). O autor explica que esses mapas vieram de seu projeto FNF. RWF usa o áudio que acompanha os mapas, de 136,65 segundos, para manter a sincronização, e adapta as quatro colunas preservando todos os instantes e sustains do jogador. As mesmas notas são espelhadas na pista do adversário para acompanhamento visual; os lados não são uma transcrição de um duelo FNF original. A seleção oferece **Classic 4K** e **Expert 4K**, sem redução automática. O pacote público foi obtido pelo espelho Sayobot e fixado por SHA256 no gerador; os arquivos .osu são preservados com finais de linha normalizados para LF. [Música original pelo compositor](https://dmdokuro.bandcamp.com/track/fly-of-beelzebub).

Instrumental e vozes de Come Along With Me e Silly Billy foram misturados sem deslocar o início. As três gravações foram convertidas para Vorbis mono a 22.050 Hz. Os mapas-fonte e respectivos hashes estão em charts/source-bonus; o preparo reproduzível está em tools/prepare_bonus.py. Os arquivos são incluídos no pacote e funcionam offline após instalar/atualizar. A autoria de músicas/mapas permanece com os criadores citados; não estão sob a licença MIT do código.


## Weeks de Kapi e Tabi — 29/10/2026

- **Arcade Showdown / Kapi:** Wocky, Beathoven, Hairball e Nyaw, de PaperKitty e equipe. Gravações e mapas da fonte [Zyflx/FNF-VS-Kapi-V1-Source](https://github.com/Zyflx/FNF-VS-Kapi-V1-Source/tree/b8cba51ccfaf531a0ba499183425fcb192780fb2), usando os OGG de instrumental e vozes. O port contém mapas Normal e Hard com as mesmas cabeças em algumas faixas; o RWF preserva esse conteúdo, sem inventar notas extras.
- **Vs. Tabi:** My Battle, Last Chance e Genocide, de Tenzubushi e equipe. Gravações e mapas da fonte [FirePlayz132/FnfVsTabi](https://github.com/FirePlayz132/FnfVsTabi/tree/31f8d17860de95ac3f41ab3c1f524020c2393bda).

As sete faixas aparecem na seleção comum, depois do Garcello. Fácil usa o mapa Normal e Normal usa Hard. A conversão preserva instantes absolutos, lados e sustains, unifica cabeças duplicadas e mistura instrumental/vozes sem deslocamento. Áudios e mapas são incluídos para uso offline. Cenas, inimigos originais, diálogos e mecânicas exclusivas dos mods não são portados; são usados o cenário e os personagens do RWF. Fontes, hashes e preparo estão em `tools/prepare_weeks.py` e `charts/source-weeks`. Os direitos dos mods permanecem com seus criadores, fora da licença MIT do código.

Ícone da janela e do atalho Windows: conversão da cabeça aprovada da jogadora, arte em `assets/ui/player-normal.png`; ICO multirresolução em `assets/ui/game.ico`. Sem alteração do desenho original.


Uniformes dos dois personagens: polos da Seduc Ceará adaptadas com assistência de IA a partir da fotografia fornecida em 29/10/2026, preservando o estilo e as poses aprovados. Foram atualizados os 18 quadros ativos da jogadora (idle, canto, erro e derrota), seus PNGs de fallback e as cinco poses do adversário. A camisa tem gola branca, barras/ombros verdes e amarelos, faixas curvas verdes/amarelas e brasão simplificado. Calças, tênis, microfones, expressões de erro e os ícones de rosto foram mantidos. Os sprites foram recortados com escala uniforme e pés em y=486, em canvas RGBA 512 × 512.
