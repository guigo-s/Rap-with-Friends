# Rap with Friends

Interface renovada a partir das referências oficiais do FNF: **Jogar** e **Opções** no menu, sem modo história. Jogar tem lista com rolagem suave, recorde e dificuldade; Espaço ouve a faixa e Enter joga. Pausa com seleção por teclas/clique; vitória com resultados, rank e pontuação animado; morte com fundo preto, pose azul e Tentar de novo. Ao sair da partida, a seleção da mesma música/dificuldade é preservada.

Onstreet (wepfont.com) nos títulos e Street demo (fontsandfashion) no logotipo, com Noto para textos, números e caracteres ausentes nas versões gratuitas. As versões do DaFont são pessoais/demo, não licenças comerciais; consulte [os avisos das fontes](assets/fonts/FONTES-TERCEIROS.md). O menu toca um novo instrumental original de funk/hip-hop a **102 BPM**, com baixo sincopado, órgão, lead e bateria. [Referências e funcionamento da interface](docs/INTERFACE.md).

Visual com sombras suaves no chão, contraste discreto nas bordas do cenário, brilho nos receptores ativos, sustains com reflexo e partículas de acerto em estrela. A identidade das artes da artista é preservada; os dois personagens agora vestem a farda branca, verde e amarela da Seduc Ceará.

HUD sem faixas, nomes ou campos escuros: tempo da música no centro, vida e pontuação com contorno sobre o cenário. Fontes Noto incluídas no pacote garantem leitura consistente. Setas com stroke preto. A plateia e o idle do adversário seguem o metrônomo. O idle da jogadora acompanha a plateia no metrônomo; as poses de canto dela usam a mesma suavização do adversário. Canto só dispara em acertos e sustains válidos; teclas vazias disparam uma animação curta de erro (dois frames por direção), azulada e com três riscos azuis na testa. Com Ignorar teclas vazias desligado, apertar fora de uma nota quebra o combo e conta um erro. Ligado em Opções, teclas vazias não penalizam; notas perdidas e sustains interrompidos continuam contando. A escolha é salva; o padrão é desligado. O alvo continua acompanhando a tecla pressionada.

![Poses normais com dois frames](docs/previews/normal-animations.gif)

![Splashes, plateia e julgamentos animados](docs/previews/hit-effects.gif)

[Movimento do adversário](docs/previews/opponent-motion.gif) · [Movimento da jogadora](docs/previews/player-motion.gif)

[Vitória](docs/previews/victory.png) · [Game over](docs/previews/gameover.png)

**Velocidade** em Opções ajusta a velocidade visual entre 0,5x e 4,0x (padrão 1,8x). Não altera os tempos do mapa nem o áudio. O lobby toca um instrumental funk/hip-hop original de 102 BPM em loop; M alterna o som. Botões reagem ao cursor, clique e navegação. Acertos geram splashes coloridos e julgamentos com salto e cores distintas. Alvos acompanham as teclas até serem soltas, inclusive antes da contagem terminar; o canto exige uma nota válida; segurar não acerta automaticamente novas notas de toque. A plateia também comprime no ritmo, preservando os JPG originais.

![Menu principal](docs/previews/menu.png)

![Configuração de teclas](docs/previews/controls.png)

Em **Opções → Controles**, há duas teclas por direção. Usa as setas para selecionar uma célula e Enter para capturar a nova tecla, ou clica nela. Esc cancela; Backspace restaura WASD e setas. Conflitos trocam as duas teclas. Atalhos do sistema/menu são reservados. As escolhas são guardadas, utilizadas nos acertos e sustains e mostradas durante o jogo. Opções também permite ajustar o offset de áudio, tela inteira, som e plateia.

Interface inspirada no FNF: menu principal com Jogar e Opções, letras grandes contornadas e seleção de dificuldade. No Garcello, Kapi e Tabi, **Fácil = Normal do FNF** e **Normal = Difícil do FNF**, com os JSON de origem preservados em `charts/source-fnf` e testes de equivalência das notas e sustains. As setas de jogo têm cerca de 92 px e os receptores 101 px. O adversário comprime na batida e recupera a altura com os pés apoiados. A jogadora suaviza as poses de canto, com o idle com o bouncy antigo sincronizado com a plateia. A jogadora usa o desenho original no idle, sem alternar frames. As quatro direções têm dois frames, no mesmo ritmo curto dos frames de erro. O primeiro frame preserva o desenho aprovado; o segundo acrescenta um pequeno movimento. Cada acerto reinicia a pose, incluindo notas repetidas. Os recordes dos mapas novos são separados dos antigos.

O jogo inclui os dois cenários do parque feitos pela artista: com e sem plateia. Pressiona **C** para alternar, inclusive durante a música, ou usa o botão **CENÁRIO** na seleção de faixas. A preferência é guardada. A jogadora já usa as cinco poses PNG criadas com base nas referências da equipa (idle, esquerda, baixo, cima e direita); as quatro poses de canto têm dois frames e suavização, com o idle com o bouncy antigo sincronizado com a plateia.

![Parque sem plateia](docs/previews/gameplay-sem-plateia.png)

Jogo de ritmo em **Python**, para apresentar o curso de informática à comunidade escolar. Cenário de batalha, adversário à esquerda, jogador à direita e quatro setas para cada lado. Inclui Headache, Nerves e Release, do mod Garcello, e as weeks clássicas do Kapi e do Tabi. A jogadora e o adversário usam as artes preparadas a partir dos designs da artista.

Repositório: [guigo-s/Rap-with-Friends](https://github.com/guigo-s/Rap-with-Friends).

## Jogar no Windows com apenas um download

1. Abre **Releases → Instalar Rap with Friends** neste repositório.
2. Descarrega apenas **CONFIGURAR.bat** e executa-o.
3. Quando terminar, usa o atalho **Rap with Friends** no Ambiente de Trabalho.

O instalador descarrega o jogo do GitHub, uma cópia portátil do Python 3.12.10 e as dependências. Não é necessário instalar Python ou Git previamente. Requer Windows 10/11 de 64 bits e internet durante a configuração e as atualizações. A instalação normal é por utilizador, sem pedir privilégios de administrador.

Depois da primeira configuração, o jogo funciona offline. Na pasta `%LOCALAPPDATA%\RapWithFriends` ficam:

**Repositório privado:** ao configurar, o programa prepara o GitHub CLI oficial e inicia o login no navegador. Copia o código mostrado na janela, abre a página indicada (se não abrir automaticamente), entra na tua conta e autoriza o GitHub CLI. A conta precisa de acesso a `guigo-s/Rap-with-Friends`. Não é necessário criar ou copiar tokens pessoais. O GitHub CLI gere a sessão e reutiliza-a nas atualizações; para jogar depois de instalado, não é necessária autenticação. A senha é introduzida apenas na página do GitHub, nunca no instalador.

| Ficheiro | Função |
| --- | --- |
| `CONFIGURAR.bat` | Instalar novamente a versão mais recente |
| `INICIAR.bat` | Abrir o jogo sem descarregar atualizações |
| `ATUALIZAR.bat` | Buscar a versão mais recente do ramo `main` no GitHub |

Fecha o jogo antes de atualizar. A atualização é preparada e verificada antes de substituir a instalação atual. Os recordes ficam fora da pasta do programa e são preservados. A pasta `app.previous` guarda a versão anterior e as respetivas dependências.

O `CONFIGURAR.bat` já aponta para `guigo-s/Rap-with-Friends`, no ramo `main`. Tanto o ficheiro do código-fonte como o publicado em Releases dispensam a introdução do endereço.

## Prints da gameplay

Capturas automáticas da versão com as artes da equipa:

![Headache](docs/previews/gameplay-headache.png)

[Print de Nerves](docs/previews/gameplay-nerves.png) · [Print de Release](docs/previews/gameplay-release.png)

Na gameplay, o adversário aparece 25% maior que a jogadora, com escala proporcional e pés alinhados no chão. O adversário tem balanço contínuo, compressão leve durante o canto e suavização da inclinação ao trocar de direção e voltar ao idle. O movimento usa o relógio da música e congela na pausa. O adversário usa as cinco poses do primeiro design aprovado, com a polo branca/verde da Seduc Ceará, óculos com raios e tênis verdes. Os dois personagens têm três ícones conforme sua própria vida: confiante a partir de 50%, quase perdendo entre 25% e 50%, e desesperado até 25%. A jogadora mantém o cabelo castanho com azul e ganha suor, três linhas azuis e olhos em espiral nos estados de nervosismo.

Os dois ícones da barra de vida têm a mesma altura visual de 92 px e aumentam 20% na batida, preservando a proporção de cada rosto, regressando suavemente ao tamanho normal. A barra usa contorno preto com cantos retos, vermelho `#ff0000` para o adversário e verde `#66ff33` para o jogador, conforme a referência visual. Os ícones acompanham a divisão das cores. O efeito usa o tempo da música e o BPM, acompanha a pausa e funciona tanto com a arte da equipa como com os ícones provisórios.

![Pulsação dos ícones a 120 BPM](docs/previews/health-pulse.gif)

## Controlos

- **Setas ou A/S/W/D:** esquerda, baixo, cima e direita.
- **Enter:** escolher; **esquerda/direita na seleção:** mudar dificuldade; **Espaço na seleção:** ouvir/parar a faixa.
- **Esc/P:** pausa; **R na pausa:** recomeçar; **Backspace na pausa:** voltar à seleção.
- **F11:** ecrã inteiro; **M:** som.

Em **Jogar**, escolhe uma das dez músicas com cima/baixo; esquerda/direita altera a dificuldade e Enter inicia a batalha. Controlas apenas as setas da direita. As setas da esquerda são executadas automaticamente pelo adversário. Nas notas com cauda, mantém a tecla até ao fim: completar a cauda vale mais 100 pontos; largar cedo quebra o combo e conta como falha. Quando a vida chega a zero, a música para e aparece o game over com Tentar de novo. ENTER/R tenta novamente a mesma faixa; ESC volta à seleção.

Nas três weeks, Fácil usa Normal do mod e Normal usa Hard, sem alterar os tempos das notas. Os recordes são separados por música e dificuldade. As faixas do mod usam os mapas temporais adaptados de FNF, não uma sequência aleatória gerada pelo programa. A sincronização pode ser ajustada em **Opções**.

## Desenvolver e adicionar personagens

Para explicar o projeto, começa pelo [guia do código](GUIA-CODIGO.md). O ponto de entrada `main.py` tem 71 linhas; teclado, regras e telas ficam separados, com comentários apenas onde necessários. A janela e o atalho do Windows usam a cabeça da jogadora como ícone.

Consulta [LEIA-ME.md](LEIA-ME.md) para executar a partir do código, integrar os PNGs da artista e editar a música e o mapa de notas. Para fazer alterações, trabalha numa cópia do repositório, não dentro de `app`: uma atualização substitui essa pasta. A versão anterior só fica guardada até à atualização seguinte.

As setas da artista já estão integradas: **amarelo/esquerda, roxo/baixo, azul/cima e vermelho/direita**. O rosto com olhos em espiral aparece quando o jogador tem pouca energia. O [guia da artista](GUIA-DA-ARTISTA.md) explica como começar com um único desenho de corpo inteiro, passar a cinco poses e, depois, acrescentar quadros de animação. O jogo aceita tanto poses estáticas como pastas com PNGs numerados.

## Publicar o instalador no GitHub

O repositório pode ser **público ou privado**. Num repositório privado, só quem tiver acesso consegue instalar e atualizar; o instalador pede autenticação. Publica todos estes ficheiros no ramo `main` e ativa GitHub Actions.

O workflow **Testar Windows** prepara o Python portátil, instala as dependências e executa testes do jogo num runner Windows. Após os testes passarem, **Publicar CONFIGURAR.bat** cria a release `instalador`, com o endereço do repositório incluído no ficheiro. Também é possível executar esse segundo workflow manualmente.

Depois de a primeira release ser publicada, o endereço estável para partilhar é [descarregar CONFIGURAR.bat](https://github.com/guigo-s/Rap-with-Friends/releases/download/instalador/CONFIGURAR.bat). Como o repositório é privado, é preciso iniciar sessão numa conta com acesso para descarregar esse ficheiro. Não precisas de reenviar ficheiros aos alunos: quando publicares alterações em `main`, basta usarem `ATUALIZAR.bat`.

Os downloads vêm de GitHub, python.org, bootstrap.pypa.io e PyPI. O GitHub CLI é descarregado da release oficial `cli/cli`, com verificação SHA256 do arquivo. A sessão é gerida pelo GitHub CLI (cofre de credenciais do Windows quando disponível; configuração em `github-auth`). Para terminar a sessão neste computador, abre o PowerShell e executa:

```powershell
$env:GH_CONFIG_DIR = "$env:LOCALAPPDATA\RapWithFriends\github-auth"
& "$env:LOCALAPPDATA\RapWithFriends\github-cli\gh.exe" auth logout --hostname github.com
```

 O código-fonte inclui os instaladores e workflows para revisão. Confia apenas no repositório da tua equipa: as atualizações executam o código lá publicado.

## Recuperar e desinstalar

Se uma atualização não descarregar ou não passar nas verificações, volta a executar `ATUALIZAR.bat`; a instalação ativa é mantida. Se precisares de recuperar a versão anterior após uma atualização concluída, fecha o jogo, renomeia `app` para `app.com.problema` e `app.previous` para `app`.

Para desinstalar, fecha o jogo, elimina `%LOCALAPPDATA%\RapWithFriends` e o atalho no Ambiente de Trabalho. Essa pasta inclui os recordes; copia `progress.json` antes se os quiseres guardar. O Python portátil pertence só ao jogo e sai com essa pasta.

Código, cenário e conteúdo original: MIT. As músicas e mapas do mod Garcello têm autoria e direitos próprios; consulta [CREDITOS.md](CREDITOS.md).
