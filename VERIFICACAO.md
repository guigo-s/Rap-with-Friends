# Verificação desta entrega

- Python usado nos testes: 3.12.14, Linux.
- `python -m unittest discover -s tests -v`: **7 testes passaram**. Cobrem limites de precisão, tecla errada, acerto duplicado, falhas, combo, adversário, os dois mapas de dificuldade, rejeição de dados inválidos e geração de áudio.
- Compilação dos ficheiros Python: sem erros de sintaxe.
- WAV de demonstração incluído: mono, PCM de 16 bits, 22 050 Hz, aproximadamente 51,7 segundos.
- **A execução gráfica e o teste integrado `--smoke-test` não foram executados**, porque não foi possível instalar Pygame neste ambiente. Não foi realizado um teste num computador Windows.

Antes da apresentação, abrir `Iniciar Windows.bat` num computador da escola, completar uma batalha com som, experimentar pausa, ecrã inteiro e ambos os níveis. O primeiro lançamento requer Python e internet para instalar a biblioteca. Consultar `LEIA-ME.md`.

## Instalador e atualizador GitHub

Foram acrescentados `CONFIGURAR.bat` independente, `INICIAR.bat`, `ATUALIZAR.bat`, Python portátil privado e verificação de dependências antes da troca da aplicação. O workflow `.github/workflows/windows.yml` testa estes passos num runner Windows e gera capturas. `.github/workflows/installer.yml` publica o instalador após os testes.

Estes workflows foram preparados, mas ainda não foram executados no GitHub nesta entrega. A publicação depende da ligação à conta e do endereço do repositório. Não foi possível validar PowerShell ou executar os ficheiros `.bat` neste ambiente Linux. O instalador só pode descarregar o jogo depois de os ficheiros estarem publicados no repositório.

Os dois ficheiros YAML foram analisados sem erros de estrutura. O bootstrap foi verificado quanto ao separador do código PowerShell, conteúdo ASCII e terminações de linha Windows. Os sete testes Python voltaram a passar após a integração do diretório de dados do instalador.

O instalador e o atualizador também suportam repositórios privados através do endpoint GitHub API `zipball`. Quando o acesso anónimo é recusado, pedem um token de leitura com entrada oculta; não o escrevem no manifesto ou no disco. Esta autenticação ainda não foi validada contra o repositório privado do utilizador.

Destino configurado: `guigo-s/Rap-with-Friends`, ramo `main`. A tentativa de consulta com `gh api` foi bloqueada pela rede (`socket: operation not permitted`); a tentativa de acesso adicional foi interrompida. Não foi possível confirmar a validade das credenciais ou publicar ficheiros. Existe um guia de publicação manual em `PUBLICAR-NO-GITHUB.md`.

## Correção do erro de importação rapfriends

Foi reproduzido `ModuleNotFoundError: No module named 'rapfriends'` ao importar o ponto de entrada num processo Python isolado, sem a pasta do jogo nos caminhos de importação. O arranque agora acrescenta explicitamente a pasta de `main.py`; o instalador inclui `..\app` no ficheiro `python312._pth` e corrige esse ficheiro nas instalações anteriores. A validação do pacote também confirma a presença de todos os módulos de `rapfriends`.

O teste de regressão falhou antes da correção e passou depois. A suite atual tem **8 testes, todos passaram** em Linux. O teste de importação substitui a biblioteca gráfica por um módulo mínimo; não valida a janela, áudio de saída ou execução Windows. `CORRIGIR.bat` repara o caminho de uma instalação existente sem rede, preservando uma cópia do ficheiro original; ainda não foi executado em Windows neste ambiente.

## Login no navegador

O pedido manual de token foi substituído pelo login oficial do GitHub CLI com `auth login --web`. O instalador prepara a versão portátil do CLI, verifica o SHA256 da release, inicia o fluxo de autorização com código no navegador e reutiliza a sessão nas atualizações. `RWF_GITHUB_TOKEN` continua disponível apenas como opção de automação/CI. O bootstrap inclui o mesmo código que o atualizador. O workflow Windows inclui testes com respostas simuladas para download público, autenticação de repositório privado e recusa de conta sem acesso. O login real no navegador ainda requer verificação manual no Windows.
