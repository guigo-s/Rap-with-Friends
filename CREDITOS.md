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

Instrumental do lobby: composição procedural original de 92 BPM, com bateria boom-bap, baixo e teclas sintetizados pelo projeto, sem samples externos. Gerador em `rapfriends/audio.py`; áudio Vorbis em `assets/music/lobby.ogg`. Sons dos botões e splashes são também gerados pelo código. A plateia é animada pelo renderer a partir das duas artes da artista, sem alterar os JPG originais.

Cenários do parque com e sem plateia: artista da equipa da escola. Os dois JPG originais estão preservados em `assets/stages`; todos os direitos das artes permanecem com a artista. O jogo ajusta apenas o enquadramento durante a renderização, sem deformar os desenhos.

Jogadora: cinco poses normais com dois frames cada, geradas e ajustadas com assistência de IA a partir do desenho de corpo e dos ícones fornecidos pela artista, seguindo as correções do responsável do projeto. As referências originais permanecem da artista; os PNG estão em `assets/characters/player`. O adversário Byte continua provisório.

Setas amarelo/roxo/azul/vermelho e rosto do jogador com olhos em espiral: arte fornecida pela artista da equipa da escola. Os JPG originais são preservados em `assets/ui`; a autoria e os direitos destas artes continuam a pertencer à artista.

Código Python, cenário desenhado pelo programa, personagens provisórios Byte/Nova e instrumental de demonstração “Primeiro encontro”: conteúdo original deste projeto, sob a licença MIT em `LICENSE`.

Os desenhos provisórios não são os sprites do Garcello ou do Boyfriend. As pastas `assets/characters/opponent` e `assets/characters/player` continuam disponíveis para integrar a arte da equipa da escola.
