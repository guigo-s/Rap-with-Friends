# Rap with Friends

Protótipo jogável em **Python + Pygame**, para apresentar o curso de informática à comunidade escolar. Inspirado nas mecânicas de jogos como Friday Night Funkin. O código e o instrumental do menu são originais. Músicas e mapas de Garcello, Kapi e Tabi têm créditos e direitos próprios em CREDITOS.md. O [guia do código](GUIA-CODIGO.md) apresenta o fluxo do programa para explicar na escola.

## Começar no Windows

**Instalação automática recomendada:** descarrega apenas `CONFIGURAR.bat` da release do GitHub e executa-o. Ele descarrega o projeto, Python portátil e as dependências. Depois usa `INICIAR.bat` e `ATUALIZAR.bat` em `%LOCALAPPDATA%\RapWithFriends`. Consulta [README.md](README.md) para o funcionamento e publicação no GitHub. As instruções abaixo destinam-se a quem quer desenvolver a partir do código-fonte.

Se o repositório for privado, o instalador inicia a autenticação no navegador através do GitHub CLI oficial: copia o código apresentado, entra na tua conta e autoriza o acesso. Não precisas de criar um token pessoal. A sessão é reutilizada nas atualizações. Não é necessário login para jogar offline.

1. Instala **Python 3.10 ou superior** de <https://www.python.org/downloads/windows/>. Ativa **Add python.exe to PATH**. Python 3.12 ou 3.13 é uma boa escolha.
2. Extrai o ZIP inteiro para uma pasta onde possas escrever, por exemplo `Documentos\RapWithFriends`.
3. Prepara o ambiente de desenvolvimento com os comandos abaixo. O instalador automático usa o seu próprio Python, sem alterar esta cópia de desenvolvimento.

O jogo abre numa janela 1280 × 720 que pode ser redimensionada. Em **Jogar**, escolhe **Headache** (1:47), **Nerves** (1:55), **Release** (2:24) e as sete músicas das weeks clássicas de **Kapi** e **Tabi**. A batalha tem um cenário comum, o adversário à esquerda e o jogador à direita. Cada lado tem quatro setas. Só controlas as setas da direita; o adversário joga automaticamente à esquerda.

Também podes executar no terminal, dentro desta pasta:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
```

## Controlos

| Ação | Teclas |
| --- | --- |
| Notas: esquerda, baixo, cima, direita | Setas ou A, S, W, D |
| Navegar / escolher no menu | Cima e baixo / Enter |
| Mudar fácil / normal no menu | Esquerda e direita |
| Pausar / continuar | Esc ou P |
| Recomeçar durante a pausa | R |
| Voltar à seleção durante a pausa | Backspace |
| Repetir / voltar no resultado | Enter ou R / Esc |
| Ligar ou desligar o som | M |
| Ecrã inteiro | F11 |
| Ajustar sincronização em Opções | - e +, passos de 10 ms |

Os botões também aceitam o rato. As notas sobem: carrega quando coincidirem com o contorno. Nas notas com cauda, mantém a direção premida até ao fim. Completar uma cauda vale mais 100 pontos; soltar cedo conta como uma falha e quebra o combo. Uma tecla fora da janela conta como erro, desconta 10 pontos, reduz um pouco a vida e aciona a pose azul de erro; deixar passar uma nota conta como falha. Quando a vida chega a zero, a música para e aparece Tentar de novo.

**Pontuação:** perfeito até 45 ms = 350; boa até 90 ms = 200; quase até 150 ms = 100. A precisão pondera cada acerto a 100%, 75% ou 40%, e cada falha a 0%. Uma falha quebra o combo. A classificação final é S (95%), A (85%), B (70%), C (50%) ou D. Os recordes são separados por música e dificuldade e guardados em `%LOCALAPPDATA%\RapWithFriends\progress.json`, juntamente com o ajuste de áudio.

Usa auscultadores com fio para reduzir atraso. Se os acertos surgirem com valores negativos (adiantados), aumenta o ajuste. Se surgirem positivos (atrasados), diminui. Sem dispositivo de áudio, o jogo permite executar a parte visual, mas é preciso som para jogar com ritmo.

## Integrar a arte da equipa

Os dois personagens já usam os sprites aprovados da artista. Os arquivos podem ser atualizados preservando as proporções e o apoio dos pés.

Coloca PNGs com fundo transparente nestas pastas:

```text
assets/characters/player/idle.png
assets/characters/player/left.png
assets/characters/player/down.png
assets/characters/player/up.png
assets/characters/player/right.png

assets/characters/opponent/idle.png
assets/characters/opponent/left.png
assets/characters/opponent/down.png
assets/characters/opponent/up.png
assets/characters/opponent/right.png
```

Recomenda-se desenhar cada pose numa tela de 512 × 512 px, mantendo os pés e a escala consistentes. O programa preserva a proporção e encaixa cada PNG numa área de 245 × 270 px. A pose da direção aparece durante cerca de 220 ms. Se uma pose faltar, usa `idle.png`; sem imagens, desenha o personagem provisório. Para animar, pode usar uma pasta por pose com PNGs numerados (`idle/01.png`, `idle/02.png`, etc.). O [guia da artista](GUIA-DA-ARTISTA.md) mostra o processo, começando por um único desenho de corpo inteiro.

O carregamento e os movimentos dos sprites estão em `rapfriends/visuals.py`; a composição da batalha está em `rapfriends/telas.py`.

## Música e mapa de notas

O catálogo normal está em `charts/catalog.json`. Há três faixas do Garcello, quatro do Kapi e três do Tabi. Cada entrada aponta para os mapas de Fácil e Normal. Os áudios OGG estão incluídos em `assets/music`; não é preciso gerar música ao abrir o jogo.

Um mapa JSON guarda título, BPM, duração, caminho do áudio e lista de notas. Cada nota tem:

- `beat`: posição musical, convertida em segundos por `beat * 60 / bpm`.
- `lane`: 0 esquerda, 1 baixo, 2 cima, 3 direita.
- `side`: `player` para jogador, `opponent` para adversário.
- `length`: duração opcional da nota de segurar, em segundos.

Apenas trocar o áudio não sincroniza o mapa. Os mapas de origem estão preservados, com hashes, em `charts/source-fnf` e `charts/source-weeks`. `python -m tools.prepare_weeks` refaz as faixas de Kapi e Tabi a partir das fontes fixadas; é uma ferramenta de desenvolvimento que requer internet e FFmpeg. Não é necessária para jogar.

## Estrutura para aprender e continuar

Consulte [GUIA-CODIGO.md](GUIA-CODIGO.md). O fluxo é `main.py` → `jogo.py`, que recebe os eventos em `entrada.py`, consulta as regras em `model.py` e desenha por `telas.py` e `visuals.py`. Não há comentário em cada linha: o guia explica o fluxo fora do código.

## Verificar o projeto

Sem instalar Pygame, testa as regras e a geração de áudio:

```powershell
py -3 -m unittest discover -s tests -v
```

Com Pygame instalado, testa menus, pausa e batalhas completas sem esperar pela música:

```powershell
.venv\Scripts\python.exe main.py --smoke-test
```

Em ambientes sem ecrã, define `SDL_VIDEODRIVER=dummy` e `SDL_AUDIODRIVER=dummy`. Para uma captura, usa `python main.py --screenshot captura.png --screen play` (também aceita `menu`, `help`, `result`). Estes modos de verificação não guardam recordes pessoais.

## Problemas comuns

- **A janela fecha imediatamente:** executa o `.bat`, que mantém os erros visíveis. Confirma a instalação do Python e do Pygame.
- **A escola bloqueia instalações:** pede ao responsável de informática para preparar Python e a dependência antes do evento. Não é preciso acesso de administrador para usar uma instalação Python por utilizador.
- **Não há som:** confirma a saída de áudio do Windows, verifica a tecla M e reinicia o jogo depois de ligar os auscultadores.
- **Desfasamento:** ajusta em Opções. Bluetooth pode introduzir atraso variável.

É um protótipo de projeto escolar, ainda sem validação presencial nos computadores da escola. Inclui código-fonte, não um executável `.exe`. A licença MIT em `LICENSE` cobre o código e o conteúdo original incluído. Os conteúdos do mod Garcello estão creditados separadamente em `CREDITOS.md`. Novas músicas e artes devem ter as suas próprias permissões e créditos.
