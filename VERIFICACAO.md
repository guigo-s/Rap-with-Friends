# Verificação da versão publicada

Repositório privado: [guigo-s/Rap-with-Friends](https://github.com/guigo-s/Rap-with-Friends).

## Validação em Windows

O [workflow Testar Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39484508301) passou para o commit `f503ba3cc2d77424ca0925a7cb5ac9813c32e761`:

- Análise de sintaxe PowerShell e verificação do bootstrap independente.
- Testes com respostas simuladas: download público, autenticação privada e conta sem acesso.
- Download real da API GitHub para o repositório privado, com credencial de automação.
- Instalação do Python portátil e Pygame a partir de uma pasta nova, com espaços no caminho.
- Oito testes Python de regras, áudio e importação isolada de `rapfriends`.
- Teste integrado: menus, pausa, mudança de dificuldade, batalha perfeita e batalha sem acertos.
- Renderização de capturas de menu, jogo, instruções e resultado.
- Rejeição de pacote incompleto preservando a aplicação instalada.

Os testes de renderização usaram os drivers SDL `dummy`: não verificam som nos altifalantes, latência física ou interação presencial com a janela. Ainda é necessário experimentar no computador da escola.

## Instalação e autenticação

O `CONFIGURAR.bat` foi publicado automaticamente em [Releases](https://github.com/guigo-s/Rap-with-Friends/releases/tag/instalador). Basta descarregar esse ficheiro.

Para o repositório privado, o instalador prepara o GitHub CLI oficial, verifica o checksum e inicia `gh auth login --web`. A conta é autorizada no navegador com um código. A sessão fica sob gestão do GitHub CLI para ser reutilizada nas atualizações. O login interativo real no navegador ainda requer verificação manual pelo utilizador; o CI usa uma credencial de automação.

O erro de importação `rapfriends` foi reproduzido antes da correção e o teste de regressão passou após acrescentar o diretório do jogo aos caminhos de importação. O instalador também repara `python312._pth` nas instalações antigas. `CORRIGIR.bat` está disponível para reparação local sem rede.

Nenhuma credencial de utilizador é incluída no código ou no pacote do jogo.
