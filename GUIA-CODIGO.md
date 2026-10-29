# Como explicar o Rap with Friends

É um jogo de ritmo feito em Python com Pygame. O programa toca uma música e compara a hora em que o jogador aperta uma tecla com a hora prevista no mapa de notas. Depois atualiza os pontos, a vida e os desenhos da tela.

## Onde começar a leitura

| Arquivo | Papel |
| --- | --- |
| `main.py` | Inicia o jogo. Também recebe os argumentos opcionais usados nos testes e nas capturas. |
| `rapfriends/jogo.py` | Guarda o estado da partida, inicia a música, controla o tempo, pausa e salva preferências. |
| `rapfriends/entrada.py` | Recebe teclado e mouse. Decide a ação conforme a tela atual. |
| `rapfriends/model.py` | Regras: notas, acertos, erros, vida, pontuação e notas de segurar. Não depende da janela. |
| `rapfriends/telas.py` | Uma função de desenho para cada tela: menu, seleção, opções, controles, batalha e resultados. |
| `rapfriends/visuals.py` | Carrega PNGs e fontes; desenha setas, personagens, efeitos e barra de vida. |
| `rapfriends/config.py` | Posições das pistas, atalhos reservados e teclas padrão. |
| `rapfriends/idioma.py` | Nomes de teclas e dificuldades em português. |
| `charts/catalog.json` | Lista das músicas e caminhos dos mapas. |

A lógica principal continua igual; os arquivos foram separados para não misturar teclado, pontuação e desenho no mesmo bloco. Os comentários no código ficaram restritos a detalhes necessários. Este guia concentra a explicação para a apresentação.

## O que acontece durante o jogo

O método `run()` de `Game`, em `jogo.py`, repete quatro passos enquanto a janela estiver aberta:

1. `update()` calcula o tempo atual da música e verifica notas que passaram.
2. `event()` encaminha o teclado e o mouse para `entrada.py`.
3. `render()` escolhe a função de desenho de `telas.py`.
4. `clock.tick(120)` limita a repetição a 120 quadros por segundo.

Uma volta desse laço produz um quadro. O programa repete o laço para mostrar o movimento. A música tem seu próprio relógio: mudar a velocidade visual das setas não altera a hora dos acertos.

## Exemplo de uma nota

Uma nota com `beat=8`, `bpm=120`, `lane=0` e `side=player` deve ser apertada à esquerda do jogador quando a música chegar a `8 * 60 / 120 = 4` segundos.

Ao apertar a tecla, `entrada.py` descobre a direção pelas configurações do jogador e chama `Session.hit()`. Em `model.py`, esse método procura uma nota da mesma direção, ainda não resolvida, perto do tempo atual. Se encontrar, a diferença de tempo define Perfeito, Boa ou Quase. Pontos, sequência e vida mudam. O desenho da próxima tela mostra os novos valores e a pose de canto.

Se a nota passar da janela de acerto, `Session.advance()` registra o erro. Nas notas longas, `advance_holds()` confere se a direção continua pressionada. Quando a vida chega a zero, `Game.die()` troca a tela para a derrota. Quando a música termina com vida, `Game.finish()` salva o recorde e mostra os resultados.

## Conceitos de Python que o projeto demonstra

- Variáveis guardam vida, pontuação, tempo e música selecionada.
- Listas guardam notas e teclas; dicionários guardam preferências e o catálogo.
- `if` e `elif` decidem a ação de cada tecla e o resultado de um acerto.
- Laços percorrem eventos, notas e elementos da tela.
- Funções separam tarefas; `Note`, `Session` e `Game` organizam os dados da partida.
- JSON permite guardar e editar músicas e configurações fora do código.

## Como demonstrar na escola

Abra `main.py` e mostre que ele cria `Game` e inicia o laço. Depois mostre `run()` em `jogo.py`, uma condição de tecla em `entrada.py` e o cálculo de acerto em `model.py`. Por último, mostre uma nota JSON e a função `play()` em `telas.py`, que desenha a batalha.

Áudio, animações e instalador são partes auxiliares. Os geradores em `tools/` só preparam arquivos durante o desenvolvimento; o jogador não precisa baixar dependências extras para converter músicas. O guia explica a estrutura, mas a implementação preserva as animações, as opções e os efeitos existentes.
