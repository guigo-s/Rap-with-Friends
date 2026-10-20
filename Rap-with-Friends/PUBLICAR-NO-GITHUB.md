# Primeira publicação

Destino: <https://github.com/guigo-s/Rap-with-Friends>, privado, ramo `main`.

O instalador já contém este endereço. Antes de funcionar, o repositório precisa de receber o código do jogo. Nesta sessão, a rede bloqueou o acesso ao GitHub; nenhum ficheiro foi enviado e não foi possível confirmar a autenticação.

## Publicar pelo navegador, sem instalar ferramentas

1. Extrai `Rap-with-Friends.zip` no Windows.
2. Inicia sessão no GitHub e abre o repositório acima.
3. Escolhe **Add file → Upload files**. Se estiver vazio, escolhe **uploading an existing file**.
4. Arrasta **o conteúdo** da pasta `Rap-with-Friends` extraída para a página: `main.py`, `README.md`, `CONFIGURAR.bat`, as pastas `assets`, `rapfriends`, `tools`, `charts`, `tests` e `.github`, e os restantes ficheiros. Não envies o ZIP nem uma pasta extra a envolver tudo. Confirma que `.github/workflows/windows.yml` aparece na lista.
5. Escreve `Adicionar jogo e instalador Windows` e confirma **Commit changes** no ramo `main`. Se o repositório ainda estiver vazio, confirma nas definições que o ramo inicial fica com o nome `main`.

Depois, abre o separador **Actions**. O workflow **Testar Windows** verifica os scripts, prepara o Python portátil e testa o jogo. Se passar, o workflow **Publicar CONFIGURAR.bat** publica o instalador em **Releases → Instalar Rap with Friends**. Consulta os logs se algum passo falhar; os testes Windows ainda não foram executados nesta sessão.

Endereço do instalador após a publicação da release:

<https://github.com/guigo-s/Rap-with-Friends/releases/download/instalador/CONFIGURAR.bat>

O `CONFIGURAR.bat` incluído no ZIP também pode ser usado diretamente depois de o código estar no GitHub. Não precisa de esperar pela release.

## Repositório privado

Só quem tiver acesso ao repositório consegue descarregar e atualizar o jogo. O instalador pede um token pessoal GitHub, com entrada oculta. Usa um token fine-grained limitado a este repositório, com **Contents: Read**. Não o coloques em ficheiros, commits ou mensagens. Ele não será guardado pelo jogo. Para abrir o jogo depois de instalado, basta `INICIAR.bat`, sem token e sem internet.

As alterações futuras entram em `main`; os computadores instalados podem obtê-las através de `ATUALIZAR.bat`.
