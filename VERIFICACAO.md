# Verificação da versão publicada

Repositório privado: [guigo-s/Rap-with-Friends](https://github.com/guigo-s/Rap-with-Friends).

## Português, Kapi, Tabi, ícone e organização do código — 29/10/2026

Catálogo comum com dez músicas: três do Garcello, quatro da week clássica do Kapi (Wocky, Beathoven, Hairball, Nyaw) e três do Tabi (My Battle, Last Chance, Genocide). As oito faixas adicionais continuam no menu oculto. Primeiro encontro foi removida do catálogo, do WAV, do JSON e dos geradores; o jogo não a recria ao iniciar.

Os quatorze mapas das novas weeks preservam notas, lados e sustains dos mapas Normal/Hard da origem. Fácil usa Normal; Normal usa Hard. Algumas dificuldades do port do Kapi contêm as mesmas notas e são preservadas. Áudios incluídos em Vorbis mono, com instrumental e vozes misturados sem deslocamento.

Menus, opções, controles, pausa, pontuação, resultados, derrota, dificuldades e nomes de teclas em português. Títulos das músicas e nome do projeto permanecem próprios. A cabeça da jogadora é usada como ícone da janela; o atalho Windows recebe um ICO de 16 a 256 pixels. O teste local valida o contêiner ICO e a configuração do atalho; a exibição do atalho depende do Windows e não foi observada no ambiente Linux.

O main.py tem 71 linhas. Entrada em rapfriends/entrada.py, coordenação em rapfriends/jogo.py, telas em rapfriends/telas.py, regras em model.py e configurações/idioma em módulos pequenos. Não há frameworks novos nem herança extra. Comentários no fluxo extraído foram removidos; o único comentário do main explica o caminho de importação do Python portátil. GUIA-CODIGO.md descreve o laço, eventos, tempo das notas e roteiro de apresentação fora do código.

Validação Linux, Python 3.12 e pygame-ce 2.5.3 com drivers SDL dummy: suíte completa com 63 testes aprovados, incluindo equivalência das novas weeks, navegação, idioma, ícone, importação do Python portátil, controles, preferências, game over e animações. Smoke test ampliado para 40 batalhas (vitória e derrota nas duas dificuldades de todas as dez músicas). As capturas são exportadas pelo jogo.

A fotografia da farda Seduc Ceará chegou durante a execução e foi aplicada aos dois personagens. Os 18 quadros ativos da jogadora (incluindo canto, erro e derrota), os PNGs de fallback e as cinco poses do adversário foram atualizados. Canvas RGBA 512 × 512, escala proporcional e pés em y=486. Os quadros de canto mantêm dois frames e o idle continua com um quadro e balanço do metrônomo. Ícones de vida e ícone da janela preservam as cabeças aprovadas. A suíte de 63 testes foi executada novamente com os novos sprites e passou.

## Três novas faixas adicionais — 27/10/2026

Menu adicional ampliado de cinco para oito músicas, mantendo as cinco anteriores e a mesma sequência de acesso, sem divulgar o acesso na interface normal. Adicionados Come Along With Me (Pibby: Apocalypse), Silly Billy (Hit Single) e Fly of Beelzebub (Calamity).

Durações dos OGG incluídos: 205,33 s, 374,57 s e 136,65 s, respectivamente. Mapas convertidos com 1.032, 2.130 e 2.382 cabeças no total; Fly também inclui Classic com 1.448 cabeças. No mapa 4K de Fly, o jogador preserva todas as notas e o adversário acompanha uma cópia espelhada. Os JSON dos dois primeiros e os .osu Classic/Expert de Fly foram preservados, com hashes e fontes fixadas no gerador. Sem alteração do ritmo, da velocidade visual, dos sprites ou da interface principal.

Validação local Python 3.12 / pygame-ce 2.5.3 / drivers SDL dummy: testes de integridade e equivalência dos mapas, importação 4K e sustains, áudio Vorbis, acesso oculto, ausência de faixas adicionais no catálogo normal e conclusão perfeita das três músicas com retorno à mesma seleção. A suíte completa tem 59 testes. Captura do menu adicional gerada diretamente pelo renderer; créditos e limites das adaptações detalhados em CREDITOS.md.

## Play, fontes urbanas e novo lobby — 26/10/2026

Validação local Linux com Python 3.12 e pygame-ce 2.5.3, drivers SDL dummy: **56 testes aprovados, sem skips**, incluindo sete regressões novas da interface. Smoke test com **16 batalhas**: oito vitórias e oito derrotas. O workflow Windows continua validando instalação, rollback e capturas após a publicação; os resultados históricos abaixo correspondem às versões indicadas.

Story Mode foi removido do fluxo, dos comandos e da exportação de capturas. O menu tem apenas Play e Options. A seleção de músicas tem rolagem suave, mouse/roda/setas, recorde por faixa/dificuldade e prévia com Espaço sem sobrepor o lobby. A pausa tem três escolhas navegáveis. Vitória volta ao Play preservando a seleção; Replay/R repete. Morte em fundo preto usa Retry, mantém a faixa/dificuldade e não grava recordes. Transições de confirmação não bloqueiam o loop nem executam a ação duas vezes.

Onstreet e STREET demo do DaFont foram incluídas sem alteração; créditos e restrições pessoais/demo constam em assets/fonts/FONTES-TERCEIROS.md. Os testes verificam fallback para acentos e glifos ausentes da demo. O novo lobby é uma composição original a 102 BPM, 16 compassos, 37,647 segundos, PCM mono 22.050 Hz convertido para Vorbis. Pico do PCM: 19.547/32.767, sem clipping. O pulso do menu usa o início real da reprodução. O gerador reproduz o WAV sem dependências extras.

Os prints foram exportados diretamente pelo jogo, incluindo Play, opções, controles, pausa, vitória e game over. Fontes do FNF e lista dos comportamentos adaptados: docs/INTERFACE.md. O idle antigo da jogadora continua com a compressão e inclinação do metrônomo, junto com a plateia; o canto continua suave. A restauração do idle foi publicada na versão 12d00fef943c9fc343e0c53cdb939aa27a954f55 e é coberta novamente pelos testes de renderização desta versão.

## Jogadora suave, idle parado e novas telas — 25/10/2026

Código: `fb7a6c8752220afa925f783cbed0d228eea7a1b1`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40223665468): **49 testes e 16 batalhas automáticas aprovados**, com oito vitórias e oito derrotas, instalação e capturas.

A jogadora usa a mesma suavização de inclinação/escala no canto que o adversário. Seu idle não tem pulso nem balanço periódico: apenas o assentamento da última pose, depois fica parado. Os testes verificam idle estático, continuidade das poses, pausa, reinício e pés apoiados. O adversário e os ícones mantêm seus pulsos.

Ao chegar a zero de vida por nota perdida, sustain interrompido ou tecla errada com Ghost Tapping desligado, a música para e entra game over. A tela tem a pose azul de derrota própria da jogadora, microfone no chão, coração partido animado, Retry, seleção por teclas/clique e sons originais de queda e loop de retry. ENTER/R repete a mesma faixa/dificuldade, incluindo músicas da lista extra; ESC/menu restaura o menu normal. O curto início de derrota evita reinício acidental. Derrotas não atualizam recordes. Ghost Tapping continua sem impedir penalidades por notas perdidas.

Vitória tem rank, score com contagem de entrada, combo, precisão, confetes, Full Combo/novo recorde e fanfarra original. Story Mode continua para a próxima faixa e sinaliza conclusão da week. A pausa ganhou botões de continuar, reiniciar e menu. A nova arte foi gerada a partir das referências aprovadas, preservando o design da artista; nenhuma arte/som do game over original foi copiada.

Testes cobrem derrota por entrada errada, derrota com Ghost Tapping ligado, ausência de recorde em derrota, retry da mesma música extra, vitória e continuação da semana, além do PCM dos três novos sons. As prévias victory.png, gameover.png, player-motion.gif, gameplay-headache.png e hit-effects.gif em docs/previews foram geradas pelo jogo no Windows. Os GIFs são silenciosos. As cinco prévias são transmitidas nos logs; pausa e as demais capturas ficam no artefato do workflow.

## Movimento suave, Ghost Tapping e acabamento visual — 25/10/2026

Código: `f8024339c4f4c43f6a984fbd898cdc7996f3f574`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40219936102): **44 testes e 16 batalhas automáticas aprovados**, incluindo instalação e exportação das prévias.

O adversário mantém as cinco poses aprovadas, tamanho 25% maior e apoio dos pés, com movimento secundário contínuo: balanço de idle, compressão sutil durante o canto e suavização exponencial de inclinação/escala ao mudar de direção e voltar ao idle. As artes não foram redesenhadas. O relógio é o da música, incluindo pausa e reinício. Testes verificam continuidade, congelamento, reinício e estabilidade entre taxas de quadros.

Options agora tem Ghost Tapping ON/OFF, salvo em progress.json. O padrão é OFF. Ligado, teclas sem nota não reduzem vida, não quebram combo e não disparam a pose de erro; os alvos continuam respondendo às teclas. Acertos normais continuam funcionando. Notas perdidas e sustains interrompidos continuam penalizando. O teste verifica alternância pelo menu, gravação, carregamento, tecla vazia, acerto válido e penalidade com a opção desligada.

O acabamento inclui sombra suave nos pés, vinheta discreta só no fundo, brilho no contorno dos receptores ativos, reflexo nas caudas das notas, estrelas brancas entre os fragmentos de acerto, sombra na tipografia e diagonais suaves nos menus, além do destaque da linha selecionada em Options. As artes originais, a tela sem faixas e os três estados de vida de cada personagem foram preservados. Texturas de efeitos são reutilizadas em cache.

As prévias gameplay-headache.png, hit-effects.gif e opponent-motion.gif em docs/previews foram exportadas pela versão final no Windows. O GIF de movimento mostra 2,4 segundos do adversário em uma partida simulada, sem áudio. O exportador transmite essas três prévias nos logs; as demais continuam no artefato do workflow.

## Tamanho do adversário e dos ícones — 25/10/2026

Código: `0a720ba3ac0a174c0906fcc72da29185502d509d`, incluindo o aumento do adversário de `af2ddb166d087be2ecef20278e306b5abb4ece0e`. [Verificação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40217923250): **40 testes e 16 batalhas automáticas aprovados**, com instalação e exportação de capturas.

Na gameplay, o inimigo usa escala uniforme 1,25 em relação à jogadora. O desenho aprovado foi preservado; o render alinha os pés visíveis dos dois personagens ao chão em y=624, descontando a margem transparente dos sprites.

Os ícones agora são dimensionados pela mesma altura visível: 92 px na escala base e até 110 px no pulso. A largura acompanha a proporção de cada rosto, sem distorção. O espaço entre os centros passou a 128 px para que o cabelo da jogadora não encoste no outro ícone durante o pulso. As três expressões e seus limites de vida continuam iguais. A captura `docs/previews/gameplay-headache.png` foi exportada pela versão final no Windows.

## Inimigo aprovado e seis ícones de vida — 25/10/2026

Código final: `5a71937dd0c3f545fcf681e36a0a3675ee0da722`, incluindo as poses do inimigo publicadas em `ba0fb2ff10eee9e6e3a1ef33a18bbb24789696a8`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40215934793): **40 testes e 16 batalhas automáticas aprovados**, incluindo instalação e exportação de capturas.

O inimigo provisório foi substituído pelas cinco poses do PRIMEIRO design escolhido pelo responsável: idle, esquerda, baixo, cima e direita, com jaqueta vermelha, óculos com raios, cabelo crespo, calça azul e tênis verdes com estrelas. A extração usa uma única escala proporcional para as cinco poses, canvas RGBA 512 × 512 e pés ancorados em y=486. O balanço do metrônomo permanece.

Os dois personagens têm ícones de confiante/ganhando, quase perdendo e perdendo. A seleção usa a vida de cada um: a partir de 50%, entre 25% e 50%, e até 25%, respectivamente. A energia do inimigo é o complemento da energia da jogadora. A pulsação na batida e o tamanho base de 92 px foram preservados. A jogadora mantém cabelo castanho com azul e olhos sem esclera branca; os estados de nervosismo têm três linhas azuis, suor e espirais. Os JPGs originais da artista permanecem preservados.

O teste gráfico carrega as cinco poses, confirma os pés no chão e verifica a textura selecionada para os seis ícones nos limites de vida. `docs/previews/gameplay-headache.png` e `docs/previews/hit-effects.gif` foram exportados pelo jogo no Windows usando a versão final.

## Faixas adicionais e idle simplificado — 23/10/2026

Código: `daab83bfc0bcac2c9bfebc51bd2ecd72e52e5a67`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40041708325): **39 testes e 16 batalhas automáticas aprovados**, com instalação independente, reprodução das cinco novas faixas, pausa e capturas. Os mesmos 39 testes também passaram localmente com SDL dummy.

A nova lista só abre pela sequência de setas confirmada no menu principal. Não há botão, dica ou item extra nos menus normais. Repetição de tecla não avança a sequência; outros comandos, cliques e mudança de foco a reiniciam. O acesso não é salvo, e sair restaura o catálogo regular. Os testes verificam a entrada completa, sequência incorreta, repetição, acesso fora do menu principal e ausência de faixas extras no Freeplay regular.

Madness, Expurgation, Foolhardy, Powerdown e It's-a-Me estão incluídas com áudio Vorbis misturando instrumental e vozes, sem downloads ou dependências adicionais para jogar. As fontes estão fixadas por revisão em `tools/prepare_bonus.py`; os seis JSON originais estão em `charts/source-bonus`. Os testes comparam tempos, lados e sustains com as fontes e verificam reprodução, pausa e retorno ao menu. Notas de dano/veneno foram excluídas; scripts, cinematics e mecânicas próprias dos mods não foram portados. Madness usa Normal/Hard; as demais faixas usam o único mapa selecionado, com todas as notas de canto preservadas.

O idle da jogadora carrega somente o primeiro frame original, sem alternar os desenhos. O balanço do metrônomo continua. As quatro poses de canto e os frames de erro mantêm suas animações. A prévia geral dos sprites foi atualizada para refletir o idle com um único frame.

## Movimento das bocas nas quatro direções — 23/10/2026

Os segundos frames de esquerda, baixo e cima receberam bocas de canto mais abertas, complementando a alteração de direita. As novas imagens foram geradas usando cada segundo frame como referência individual e exportadas com escala uniforme. A linha de apoio permanece em y=486. Os dois frames de idle, os primeiros frames de todas as direções e os arquivos de direita foram preservados byte a byte nesta alteração. A prévia geral foi atualizada. Mudança apenas de arte, sem alteração do código do jogo.

## Correção da pose direita — 23/10/2026

O segundo frame de direita foi refeito usando somente o primeiro frame aprovado como referência. A exportação usa escala uniforme, preservando a proporção do desenho, em vez de ajustar largura e altura independentemente. O primeiro PNG permanece byte a byte igual ao original. Ambos os frames continuam em canvas RGBA 512 × 512, com topo y=55 e apoio y=486; a nova largura visível é 396 px, contra 397 px do primeiro. As outras poses e o código do jogo não foram alterados. A prévia geral foi atualizada e `docs/previews/right-animation-fixed.gif` mostra a correção isolada. Esta correção de arte foi verificada nos PNGs e GIFs; a validação Windows abaixo refere-se ao código inalterado.

## Dois frames nas poses normais — 23/10/2026

Código: `086b7602bf213633044505aef629e551688eea3a`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40033439269): **33 testes e 16 batalhas automáticas aprovados**, incluindo instalação independente e exportação de capturas.

Idle, esquerda, baixo, cima e direita agora carregam dois PNGs por pose. O primeiro é uma cópia exata do PNG aprovado; o segundo foi gerado com assistência de IA usando as cinco poses atuais como referência, com transparência e movimento secundário. Ambos têm canvas 512 × 512, os mesmos limites por pose e apoio em y=486. Os PNGs estáticos continuam disponíveis como fallback. As poses normais usam a mesma cadência de quatro trocas por beat das reações de erro; idle mantém o movimento do metrônomo. Acertos reiniciam a animação, inclusive quando repetem a mesma direção; sustains continuam a pose sem reiniciar em cada atualização.

O teste de renderização verifica dois frames distintos por pose e o alinhamento vertical. A prévia silenciosa `docs/previews/normal-animations.gif` mostra os dez PNGs em cinco ciclos de dois frames; ela é uma montagem das artes, não uma gravação da gameplay. O teste gráfico do Windows carrega os mesmos arquivos no renderer do jogo.

## HUD limpa, metrônomo e frames de erro — 23/10/2026

Código do jogo: `7dcf31beb88684fb2d5e502a84085b725fb86e34`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40031128764): **33 testes e 16 batalhas automáticas aprovados**, com instalação, menus e exportação de capturas.

As faixas superior e inferior, nomes dos personagens, nome da música, dificuldade/BPM e fundos dos campos de notas foram removidos da gameplay. O tempo decorrido/total aparece no centro superior. Score, erros e precisão usam Noto Sans Display com contorno; textos gerais usam Noto Sans, incluída no pacote com licença OFL. As setas agora têm stroke preto externo.

Plateia e personagens em idle compartilham o pulso da música e alternam a inclinação em batidas sucessivas. Acertos e sustains válidos acionam canto; manter tecla vazia pressionada não sustenta pose de canto. A tecla continua visível no alvo. Pressão errada quebra combo, reduz score em 10, desconta vida e dispara uma reação curta, com dois frames por direção: pele azulada e três riscos na testa. Notas perdidas e sustains interrompidos também disparam a reação. As oito imagens transparentes estão nas pastas `miss_left`, `miss_down`, `miss_up`, `miss_right`.

Novos testes verificam sincronismo do metrônomo, HUD sem rótulos antigos e despacho da pose de erro sem canto ou splash de sucesso em tecla vazia. As capturas normais e o GIF em `docs/previews` foram atualizados. A geração da prévia isolada de erro foi ajustada para usar o mesmo método de penalidade do jogo.

## Velocidade, lobby e efeitos de ritmo — 23/10/2026

Código do jogo: `0c96329c5f0ac9cc5d21d6be6c33724018462f8b`; exportador leve: `d008edfd27a4cbe05f6dd2af8bf0bc44c29de9e1`. [Validação Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/40024957780): **30 testes**, 16 batalhas automáticas, instalação e exportação aprovadas.

Scroll Speed ajustável de 0,5x a 4,0x, padrão 1,8x, independente da dificuldade e dos timestamps das notas. O teste verifica limites, gravação e preservação do mapa. Alvos e pose acompanham teclas seguradas sem expirar; repetição automática não acerta novas notas de toque, e pausa/falta de foco limpam as teclas para evitar travamento. O teste cobre mais de um minuto segurando, duas direções e soltura.

O lobby toca `assets/music/lobby.ogg`, instrumental original boom-bap de 92 BPM em canal separado; interrompe ao começar uma partida. M controla o som. Botões têm destaque ao passar o cursor, retorno de clique e tons de navegação/confirmação.

Acertos geram fragmentos coloridos em lugar do círculo; julgamentos têm cores distintas, impulso para cima e queda. A plateia é separada em textura durante a renderização pela diferença entre os dois cenários e comprime na batida sobre o fundo sem plateia. Os JPG originais não são alterados. Os efeitos usam o relógio da música e ficam parados na pausa. Testes verificam plateia animada, fundo vazio estável, duração dos splashes e cores/movimento do julgamento.

O GIF `docs/previews/hit-effects.gif` é uma demonstração silenciosa com julgamentos alternados para visualizar as cores. O exportador limita os logs a três prévias para permitir leitura pelo conector; todas as capturas continuam no artefato Windows.

## Controles, mapas FNF, bounce e menus — 23/10/2026

Código: `074421dd4b594f7d4f52b7f5af2a7782bee9b440`. O [teste Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39991366346) passou: **26 testes**, 16 batalhas automáticas, instalação, menus e exportação de capturas e GIFs.

- Garcello: Fácil corresponde aos JSON Normal do FNF e Normal corresponde aos JSON Hard. Cópias dos seis arquivos estão em `charts/source-fnf`; testes comparam todas as notas convertidas, lados e sustains com as origens. Os hashes normalizam quebras de linha do checkout Windows.
- Setas com aproximadamente 92 px e receptores com 101 px, com a área de desenho ampliada para evitar corte dos topos.
- Movimento por compressão na batida e recuperação exponencial, com os pés apoiados. O teste confirma que o topo desce no beat e o apoio não muda. É uma transformação dos sprites completos, não uma animação separada da cabeça.
- Menu principal, Story Mode, Freeplay, Options e Controls redesenhados em Pygame com inspiração visual no FNF. Não são uma reprodução exata das fontes e artes da interface original.
- Duas teclas por direção, captura por teclado/clique, troca de conflitos, restauração e persistência. Testes confirmam leitura das preferências e acertos com a tecla alterada. As mesmas associações alimentam as notas de segurar.

As prévias atualizadas em `docs/previews` incluem menu, seleção, configurações, controles, gameplay e o GIF `character-bounce.gif`. Os recordes dos novos mapas têm uma chave própria para não misturar resultados das dificuldades anteriores.

## Parque da artista e jogadora — 23/10/2026

Código: `d4389f16e1f57492ce3864697b6299b236d03a38`. O [teste Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39983716282) passou: 21 testes, 16 batalhas automáticas, instalação e capturas do parque com e sem plateia.

Os dois JPG originais estão em `assets/stages`. O enquadramento preserva a proporção e prioriza o gramado. C alterna a plateia sem interromper a música, com preferência guardada; há também botão na seleção de faixas. A jogadora usa cinco poses estáticas transparentes em `assets/characters/player`, incluindo a pose direita corrigida. O carregador mantém os pés no chão apesar da margem transparente dos PNGs. O adversário ainda é o personagem provisório Byte.

Os testes verificam a presença das duas artes e cinco poses, a troca de cenário durante o jogo e a gravação da preferência. As prévias em `docs/previews` foram exportadas pelo jogo nesta versão.

## Barra de vida da referência e ícones maiores — 21/10/2026

Código: `dcc6e95d3a75ac6a94d4011685182117ff615c13`. O [teste Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39641705714) passou com 19 testes, 16 batalhas automáticas, instalação e capturas reais do jogo.

A barra tem contorno preto de cantos retos, vermelho `#ff0000` no lado do adversário e verde `#66ff33` no lado do jogador. Os ícones passaram de 52 para 92 px e mantêm a pulsação de 20% na batida, acompanhando a divisão das cores. A pontuação foi reposicionada abaixo dos ícones. Os prints e o GIF em `docs/previews` foram gerados novamente pelo jogo nesta versão. Os corpos dos personagens continuam provisórios até a chegada das referências completas da artista.

## Ícones pulsando e prints — 21/10/2026

Código: `702f914f68e7dc63359708cc845660e83f8deb33`. O [workflow Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39635644062) passou com **19 testes**, 16 batalhas automáticas e exportação de três prints PNG de 1280 × 720 e um GIF da barra de vida.

Ambos os ícones pulsam no início de cada beat, com retorno suave, usando o relógio da música. O efeito também funciona nos ícones provisórios e fica congelado quando o jogo é pausado. O posicionamento mantém espaço entre os dois ícones mesmo nos extremos da energia. O teste de desenho verifica que o tamanho máximo coincide com beats inteiros e diminui entre eles.

Os prints são gerados pelo próprio jogo em partidas simuladas; o GIF é silencioso e tem um ciclo de 500 ms (120 BPM). Os ficheiros estão em `docs/previews`. Pillow é usado apenas pela ferramenta de exportação no CI; não é uma dependência extra para jogar.

## Artes da equipa e sprites — 21/10/2026

Código: `21d9c0769fa8c0a415ff5bc1627abb1386253b2b`. O [teste Windows](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39634115704) passou: **18 testes**, 16 batalhas automáticas e capturas incluindo energia baixa.

Foram integrados os JPG originais das quatro setas, com amarelo/esquerda, roxo/baixo, azul/cima e vermelho/direita, e o ícone do jogador com olhos em espiral para energia até 25%. Os originais não são modificados: orientação, corte de enquadramento do rosto e transparência do preto exterior são tratados em texturas durante a renderização. Os testes verificam a paleta, orientação, transparência, preservação de detalhes pretos internos e carregamento de poses animadas.

O jogo aceita poses PNG estáticas e pastas de quadros numerados, com fallback para idle. As instruções para a artista estão em GUIA-DA-ARTISTA.md. O sprite de corpo inteiro e o ícone de expressão normal ainda dependem das artes da equipa.

## Versão com cenário e músicas Garcello — 21/10/2026

Código validado: `3849c1b998064077abbc5673a41704f574024015`.

O [teste Windows desta atualização](https://github.com/guigo-s/Rap-with-Friends/actions/runs/39628406899) passou: **15 testes**, leitura dos três áudios OGG e da demo, **16 batalhas automáticas** (acertos perfeitos e sem acertos, nas quatro músicas e duas dificuldades), sustains, pausa, seleção e geração de oito capturas. A publicação automática do instalador também passou.

A batalha agora tem um cenário comum, adversário à esquerda, jogador à direita, quatro setas por lado e barra de energia partilhada. Os mapas de Headache, Nerves e Release preservam os tempos e os lados dos JSON FNF, incluindo notas de segurar; a arte dos personagens continua provisória. Os conteúdos do mod estão creditados em CREDITOS.md.

O teste Windows detetou que os OGG iniciais incluíam a capa dos MP3 como vídeo Theora. Os ficheiros foram corrigidos para conter apenas áudio Vorbis e foi acrescentado um teste de regressão do cabeçalho. Também foi verificada a orientação visual das setas esquerda/direita. Os ficheiros atuais passam no leitor Pygame em Windows.

Os testes gráficos usam SDL dummy: continuam a ser necessários testes presenciais de som, latência e teclado no computador da escola.

## Histórico da primeira versão

## Validação em Windows da primeira versão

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
