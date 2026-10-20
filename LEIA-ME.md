# Rap with Friends

Protótipo jogável em **Python + Pygame**, para apresentar o curso de informática à comunidade escolar. Inspirado nas mecânicas de jogos como Friday Night Funkin. Código, instrumental de demonstração e desenhos provisórios originais; não inclui ficheiros do jogo original.

## Começar no Windows

**Instalação automática recomendada:** descarrega apenas `CONFIGURAR.bat` da release do GitHub e executa-o. Ele descarrega o projeto, Python portátil e as dependências. Depois usa `INICIAR.bat` e `ATUALIZAR.bat` em `%LOCALAPPDATA%\RapWithFriends`. Consulta [README.md](README.md) para o funcionamento e publicação no GitHub. As instruções abaixo destinam-se a quem quer desenvolver a partir do código-fonte.

Se o repositório for privado, o instalador inicia a autenticação no navegador através do GitHub CLI oficial: copia o código apresentado, entra na tua conta e autoriza o acesso. Não precisas de criar um token pessoal. A sessão é reutilizada nas atualizações. Não é necessário login para jogar offline.

1. Instala **Python 3.10 ou superior** de <https://www.python.org/downloads/windows/>. Ativa **Add python.exe to PATH**. Python 3.12 ou 3.13 é uma boa escolha.
2. Extrai o ZIP inteiro para uma pasta onde possas escrever, por exemplo `Documentos\RapWithFriends`.
3. Prepara o ambiente de desenvolvimento com os comandos abaixo. O instalador automático usa o seu próprio Python, sem alterar esta cópia de desenvolvimento.

O jogo abre numa janela 1280 × 720 que pode ser redimensionada. A demo chama-se **Primeiro encontro**, tem 112 BPM e dura aproximadamente 51 segundos. Os primeiros compassos servem para ouvir o ritmo; Byte e Nova alternam as suas frases. Só controlas as setas do lado direito.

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
| Voltar ao menu durante a pausa | Backspace |
| Repetir / voltar no resultado | Enter ou R / Esc |
| Ligar ou desligar o som | M |
| Ecrã inteiro | F11 |
| Ajustar sincronização em Como jogar | - e +, passos de 10 ms |

Os botões também aceitam o rato. As notas sobem: carrega quando coincidirem com o contorno. Não há notas longas nesta versão. Uma tecla fora da janela não desconta pontos; deixar passar uma nota conta como falha. A música continua até ao fim, mesmo com falhas, para facilitar demonstrações públicas.

**Pontuação:** perfeito até 45 ms = 350; boa até 90 ms = 200; quase até 150 ms = 100. A precisão pondera cada acerto a 100%, 75% ou 40%, e cada falha a 0%. Uma falha quebra o combo. A classificação final é S (95%), A (85%), B (70%), C (50%) ou D. Os recordes são separados por dificuldade e guardados em `%LOCALAPPDATA%\RapWithFriends\progress.json`, juntamente com o ajuste de áudio.

Usa auscultadores com fio para reduzir atraso. Se os acertos surgirem com valores negativos (adiantados), aumenta o ajuste. Se surgirem positivos (atrasados), diminui. Sem dispositivo de áudio, o jogo permite executar a parte visual, mas é preciso som para jogar com ritmo.

## Integrar a arte da equipa

**Byte** (robô) e **Nova** (estudante) são nomes e desenhos provisórios. Podem ser substituídos pelos personagens da artista.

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

Recomenda-se desenhar cada pose numa tela de 512 × 512 px, mantendo os pés e a escala consistentes. O programa preserva a proporção e encaixa cada PNG numa área de 245 × 270 px. A pose da direção aparece durante cerca de 220 ms. Se uma pose faltar, usa `idle.png`; sem imagens, desenha o personagem provisório. Esta primeira versão usa poses estáticas com movimento rítmico, não folhas de sprites animadas.

Para mudar nomes, pesquisa `BYTE` e `NOVA` em `main.py`. Os desenhos provisórios estão em `rapfriends/visuals.py`.

## Música e mapa de notas

O ficheiro `assets/demo.wav` é um instrumental original gerado por `rapfriends/audio.py`. Não precisa de downloads. Caso o WAV não exista, o jogo gera-o na pasta de dados do utilizador.

O mapa editável está em `charts/primeiro_encontro.json`:

```json
{
  "title": "Primeiro encontro",
  "bpm": 112,
  "beats": 96,
  "audio": "demo.wav",
  "notes": [
    {"beat": 8, "lane": 0, "side": "opponent"},
    {"beat": 12, "lane": 2, "side": "player"}
  ]
}
```

- `beat` começa em zero no início do áudio. O tempo é `beat × 60 / bpm` segundos. Decimais permitem subdivisões.
- `lane`: 0 = esquerda, 1 = baixo, 2 = cima, 3 = direita.
- `side`: `player` para notas jogáveis, `opponent` para poses automáticas.
- `beats` define a duração da batalha e deve corresponder à música. Deixa pelo menos 150 ms entre a última nota e o fim.
- O modo fácil remove as notas que não estão em tempos inteiros. O normal inclui todas.

Para usar outra música, coloca um WAV ou OGG original/autorizado em `assets/`, muda `audio`, `bpm`, `beats` e edita as notas do JSON. O início do ficheiro deve corresponder ao beat zero. Apenas substituir o áudio não sincroniza as notas automaticamente. Esta versão tem uma música selecionada diretamente em `main.py` e não inclui editor de mapas.

`python tools/generate_chart.py` recria o mapa da demo **substituindo as alterações manuais**. Não é necessário executá-lo para jogar.

## Estrutura para aprender e continuar

| Ficheiro | Responsabilidade |
| --- | --- |
| `main.py` | Janela, menus, teclado, relógio, pausa e recordes |
| `rapfriends/model.py` | Notas, avaliação de acertos, combos e precisão |
| `rapfriends/visuals.py` | Interface e personagens provisórios |
| `rapfriends/audio.py` | Síntese do instrumental de demonstração |
| `charts/primeiro_encontro.json` | Música e mapa de notas |
| `tests/test_model.py` | Testes automáticos de regras e áudio |

Para a apresentação do curso, podem mostrar como eventos do teclado, tempo, coordenadas, desenho, ficheiros JSON e áudio se combinam. A próxima etapa artística é integrar os personagens da equipa; depois podem acrescentar músicas, diálogo, sprites animados e um editor.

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
- **Desfasamento:** ajusta em Como jogar. Bluetooth pode introduzir atraso variável.

É um protótipo de projeto escolar, ainda sem validação presencial nos computadores da escola. Inclui código-fonte, não um executável `.exe`. A licença MIT em `LICENSE` cobre o conteúdo original incluído. Novas músicas e artes devem ter as suas próprias permissões e créditos.
