# Como preparar as artes e os sprites

## Artes já integradas

As quatro setas usam os JPG enviados, com a direção ajustada pelo jogo:

| Direção | Cor | Tecla |
| --- | --- | --- |
| Esquerda | Amarelo | ← ou A |
| Baixo | Roxo | ↓ ou S |
| Cima | Azul/turquesa | ↑ ou W |
| Direita | Vermelho/rosa | → ou D |

Os ficheiros originais estão em `assets/ui`, sem alterações. O jogo orienta as setas e trata o preto exterior como transparente **na renderização**. As cores da arte não são substituídas. O ficheiro `assets/ui/skin.json` descreve quais imagens usar e as rotações.

O rosto com os olhos em espiral é o ícone do jogador com **25% de energia ou menos**. Falta uma expressão normal para o estado de energia alta; até existir essa arte, o jogo mantém um ícone provisório nesse estado. Um ícone é apenas o rosto na barra de energia, não o sprite de corpo inteiro no palco.

## Primeiro passo: um desenho do personagem inteiro

Não é preciso criar uma folha enorme de animação. Comecem pelo personagem **inteiro, com microfone**, numa tela de **512 × 512 px**, com fundo transparente. Reservem alguma margem à volta e alinhem os pés perto de `y = 480`, com o personagem centrado em `x = 256`.

Exportem como **PNG**, com o nome `idle.png`, para `assets/characters/player/`. Esse único desenho já aparece no jogo e recebe um pequeno movimento vertical no ritmo. Se faltarem outras poses, o jogo usa esse desenho. Para o inimigo, o mesmo esquema fica em `assets/characters/opponent/`.

O jogador fica à direita, olhando para a esquerda; o adversário fica à esquerda, olhando para a direita. Podem manter cada personagem na sua orientação e mudar apenas corpo, rosto e microfone nas poses.

## Depois: cinco poses por personagem

| Ficheiro | O que desenhar |
| --- | --- |
| `idle.png` | Parado, numa pose de descanso com o microfone |
| `left.png` | Cantando com uma inclinação ou gesto para a esquerda |
| `down.png` | Cantando mais agachado, com a cabeça e o corpo baixos |
| `up.png` | Cantando com a cabeça erguida e o corpo esticado |
| `right.png` | Outra pose cantando, com gesto para a direita |

Dupliquem a tela original para criar cada pose. **Mantenham o mesmo tamanho da tela e a posição dos pés.** Não recortem cada exportação rente ao corpo: isso faz o personagem saltar de posição ou mudar de escala. A boca, os olhos, os ombros e o microfone podem dar bastante expressão sem redesenhar tudo.

Podem começar com apenas estas cinco imagens estáticas. Não precisam de produzir dezenas de quadros para testar o personagem.

## Animação opcional: 2 a 4 quadros por pose

Quando as poses estiverem prontas, é possível animá-las. O jogo já aceita pastas de PNGs numerados:

```text
assets/characters/player/
  idle/01.png
  idle/02.png
  idle/03.png
  left/01.png
  left/02.png
  down/01.png
  down/02.png
  up/01.png
  up/02.png
  right/01.png
  right/02.png
```

Para o descanso, desenhem uma pequena descida e subida dos ombros. Nas poses cantando, podem alternar a boca e deslocar ligeiramente o microfone ou a franja. O jogo intercala os quadros e mantém o movimento no ritmo da música. Os quadros de uma pasta têm prioridade sobre o PNG único da mesma pose. Podem misturar uma pose animada com outras estáticas.

Não é necessário juntar as imagens numa spritesheet. Este formato de ficheiros separados é mais simples para a equipa editar e testar.

## Ícones adicionais e qualidade dos ficheiros

Para a barra de energia, exportem dois rostos em PNG transparente, por exemplo `player-normal.png` e `player-losing.png`, com a mesma tela (256 × 256 px é suficiente). O `skin.json` aceita as entradas `normal` e `losing` para `player` e `opponent`.

Enviem os PNGs como **ficheiro/documento**, em vez de fotografia no WhatsApp, para preservar o fundo transparente e os contornos. Guardem também o ficheiro original com as camadas no programa de desenho. Os JPG enviados já funcionam nas setas e no ícone, mas PNG é preferível para as próximas artes.
