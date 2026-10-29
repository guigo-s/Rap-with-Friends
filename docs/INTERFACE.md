# Interface: referências e implementação

Pesquisa de 26/10/2026. O código oficial foi consultado diretamente no repositório FunkinCrew/Funkin. A interface do RWF foi implementada em Python/Pygame. Artes, logotipo, personagens e composição do lobby permanecem próprios do projeto.

| Tela / comportamento pesquisado | Referência oficial | Implementação no RWF |
| --- | --- | --- |
| Menu com fundo amarelo, seleção destacada, fundo magenta na confirmação e câmera acompanhando seleção | [MainMenuState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/ui/mainmenu/MainMenuState.hx) | Fundo do parque tingido, letras com stroke, pulso a 102 BPM, deslocamento suave, realce do cursor e transição magenta/fechamento de 240 ms. Apenas Jogar e Opções; Story Mode removido. |
| Freeplay: músicas, recordes, dificuldade e navegação | [FreeplayState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/ui/freeplay/FreeplayState.hx) | Jogar usa lista vertical ao estilo do Freeplay clássico, foco com easing, recorde da faixa/dificuldade, setas e roda do mouse. Clicar seleciona; clicar na mesma faixa inicia. Enter inicia, Espaço ouve/para a gravação selecionada. |
| Opções e controles | [Options](https://github.com/FunkinCrew/Funkin/tree/main/source/funkin/ui/options) | Tipografia decorativa com texto auxiliar legível; controles de duas teclas por direção, velocidade, offset, tela inteira, som, plateia e Ghost Tapping, todos persistidos. |
| Pausa sobre o palco escurecido | [PauseSubState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/play/PauseSubState.hx) | Lista sem cartão: Continuar, Reiniciar música e Voltar à seleção. Setas/Enter e mouse funcionam; Esc/P continua, R reinicia, Backspace volta à seleção. |
| Morte: fundo preto, personagem derrotado, música de retry e confirmação | [GameOverSubState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/play/GameOverSubState.hx) | Pose azul própria centralizada, coração partido e Tentar de novo pulsando; Enter/R repete a mesma música/dificuldade, Esc volta à seleção. Intro curta bloqueia retry acidental; áudio próprio de queda e loop. Derrotas não salvam recordes. |
| Resultados: score, rank, informação da partida, fundo gráfico animado e novo recorde | [ResultState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/play/ResultState.hx) | Fundo rosa/amarelo, tipografia inclinada em movimento, score contando, rank S–D por precisão, combo, acertos/erros, Full Combo e New Best. Enter retorna à mesma seleção; Replay/R repete. |
| Música do menu e pulso | [MainMenuState](https://github.com/FunkinCrew/Funkin/blob/main/source/funkin/ui/mainmenu/MainMenuState.hx) | Nova composição funk/hip-hop de 102 BPM, 16 compassos em loop, gerada sem samples externos. O pulso começa com a reprodução do lobby. |

A referência mistura a lista do Freeplay clássico, comum nos mods citados, com a linguagem gráfica dos resultados atuais. Não há DJ animado, seleção de personagem, cápsulas de álbum, cutscenes de resultados nem reprodução integral das animações exclusivas de cada personagem do FNF. O rank S–D é calculado pela precisão do RWF; não implementa o algoritmo completo de ranks da versão atual do FNF.

O menu oculto continua com o acesso anterior, sem botão nem indicação na interface principal. Ao retornar de uma música extra, conserva-se a lista extra; sair dela para o menu principal restaura a seleção comum.

As fontes solicitadas são as versões gratuitas pessoais/demo de Onstreet e Street; [origens e avisos](../assets/fonts/FONTES-TERCEIROS.md). Fonte de corpo e números: Noto. A documentação do FNF foi utilizada como referência de comportamento; não se importaram fontes Alphabet, sprites de menu ou gravações do lobby do FNF.


Atualização de 29/10/2026: interface traduzida para português, incluindo opções, controles, pausa, derrota, resultados e nomes de teclas. A estrutura para explicar o programa está em [GUIA-CODIGO.md](../GUIA-CODIGO.md). O main.py ficou restrito à inicialização e aos argumentos de desenvolvimento.
