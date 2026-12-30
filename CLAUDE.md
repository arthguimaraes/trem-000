# Trem 000

Jogo de dedução em primeira pessoa, em Godot 4.8 com modelos do Blender. Responda e documente em português do Brasil.

## Começo de sessão
1. Leia `docs/progresso.md` e o `git log` recente.
2. Leia em `ESPECIFICACAO.md` só as seções da etapa atual, mais a 5, a 6 e a 11.
3. Escolha em `funcionalidades.json` o primeiro item da etapa atual com `"passa": false`.
4. Rode a verificação antes de mexer em algo.
5. Se a seção 4 mudou depois do commit anotado em `docs/revisao-historia.md`, ou se esse arquivo não existe, a revisão da história está pendente: veja "Agentes".

## Fim de sessão
Verificação passando, commit feito e `docs/progresso.md` atualizado com o que ficou pronto, o que falta e o próximo passo.

## Comandos
- Textos: `uv run --no-project python ferramentas/verificar_textos.py`
- Verificar tudo: `uv run --no-project python ferramentas/verificar.py`
- Abrir o jogo: `godot --path jogo`. Depois de gerar modelos, ou em um clone novo, rode antes a verificação: ela importa os arquivos.
- Capturar tela: `uv run --no-project python ferramentas/capturar.py [saida.png] [res://cena.tscn]`. Sem argumentos, grava a cena principal em `capturas/tmp/captura.png`.
- Gerar modelos: `uv run --no-project python ferramentas/gerar_modelos.py`. Roda cada script de `arte/scripts/` e grava em `jogo/modelos/`.
- Folha de contato: `uv run --no-project python ferramentas/folha.py macaneta porta_interna`. Grava em `capturas/etapa1/`. As vistas de cada peça ficam em `jogo/ferramentas/folha.gd`.
- Congelar modelos aprovados: `uv run --no-project python ferramentas/aprovar.py macaneta porta_interna`. Só o Arthur roda.
- Gerar sons da louça: `uv run --no-project python ferramentas/gerar_sons.py`
- Medir desempenho: `godot --path jogo --script res://ferramentas/desempenho.gd`. Anote em `docs/desempenho.md`. Com `-- metodos` compara os antisserrilhados; com `-- reflexo` mede o espelho.
- Comparar antisserrilhados: `uv run --no-project --with numpy --with pillow python ferramentas/serrilhado.py`
- Pontos nas bordas, antes e depois: `uv run --no-project --with numpy --with pillow python ferramentas/pontos.py PROJETO_ANTES`, com o caminho de uma cópia do projeto sem a mudança. Leva um minuto.
- Modelos de longe: `gerar_modelos.py` também grava `<peça>_longe.glb` para as peças de `PECAS_LONGE`, em `arte/padroes.py`. A troca é a 1 m. Se a verificação disser que uma peça não troca, apague `jogo/.godot/imported/<peça>.glb-*` e importe de novo.
- Esferas dos materiais: `godot --path jogo --script res://ferramentas/esferas.gd -- CAMINHO_COMPLETO.png`
- O hook `Stop` roda a verificação ao encerrar. Versões e caminhos estão em `docs/ambiente.md`.

## Decisões
- Trabalhe em uma etapa por vez. As decisões marcadas na seção 9 são do Arthur: mostre as evidências e pare.
- Em `funcionalidades.json`, altere somente o campo `passa`, e só depois de ver a prova: saída do comando ou captura aberta e olhada.
- Medidas vêm de `arte/padroes.py`; materiais, da biblioteca de doze. Antes de modelar uma peça, procure uma igual em `arte/manifesto.json`.
- O script em `arte/scripts/` é a origem do modelo. Ajuste feito pelo conector do Blender volta para o script.
- `linha_do_tempo.json` é a fonte da verdade dos horários.
- Falas novas seguem as amostras da seção 5.6 e passam pela skill `detector-escrita-ia`.
- A lógica do caso nunca depende da posição de um corpo físico. Veja a seção 11.1.
- Objeto que cabe na mão nasce com física, som de contato e, se for frágil, versão quebrada.
- Seja ambicioso no acabamento do que está na especificação. Não acrescente sistemas que não estão nela.
- Ideia nova, do Arthur ou sua, vai para `docs/ideias.md`. Ela só entra na especificação no fim de uma etapa, com a decisão dele. Pedido direto do Arthur para mudar algo agora vale na hora.
- A partir da etapa 2, toda etapa termina com uma versão jogável: exporte o `.exe` para `build/etapa-N/`, abra para conferir que funciona e crie a tag `etapa-N` no Git. Não apague as versões anteriores.
- Ao fim de cada etapa, grave em `capturas/etapaN/` as imagens finais, com nomes claros. Para movimento, deformação ou quebra, grave de 8 a 12 quadros em ordem. Inclua uma imagem com a peça nova ao lado de duas aprovadas.
- Decisão do Arthur que muda a especificação fica em `docs/decisoes.md`. Leia antes de seguir a especificação.

## Antisserrilhado (seção 7.10)
- Nenhuma borda serrilhada, tracejada ou cintilando, parada ou em movimento, em lugar nenhum: cenário, reflexos, sombras, partículas, placas, interface e menus.
- Corrija a causa, pela tabela da 7.10. É proibido borrar a tela para esconder o defeito. Nitidez artificial não pode criar contorno claro.
- As configurações ficam gravadas no projeto e valem para o jogo, o `.exe` e todas as ferramentas de captura.
- O mínimo é MSAA 4x com SMAA, ou resultado visual igual ou melhor. O menu nunca traz "desligado" por padrão. Se faltar desempenho, siga antes a ordem da seção 7.9.
- A simplificação automática de malha continua desligada onde estraga frisos. Nesses modelos, os níveis de detalhe saem do script do Blender.
- Se a causa estiver em uma peça aprovada, prepare o antes e depois e peça nova aprovação ao Arthur. A aparência de perto não muda.

## Agentes (seções 12 e 13)
- Ficam em `.claude/agents/`. Cada um julga só a própria área e não edita o projeto. Rodam no fim do trabalho da área, e não a cada mudança pequena.
- Ordem de chamada e etapas de cada um:
  - `editor-de-historia`: 3 e 7, e nos casos abaixo
  - `artista-tecnico`: 1, 2, 4, 5 e 6
  - `diretor-de-arte`: 1, 2, 4, 5, 6 e 7
  - `diretor-de-animacao`: 4, 5, 6 e 7
  - `level-designer`: 3, 5 e 6
  - `game-designer`: 3, 5 e 7
  - `designer-ux`: 3, 5 e 8
  - `testador`: 3, 5, 6, 7, 8 e 9
  - `revisor` e `produtor`: todas, de 1 a 9
- O `editor-de-historia` roda na primeira leitura da seção 12, sempre que a seção 4, as fichas ou as falas mudarem, e antes da etapa 3. A etapa 3 não começa com furo em aberto. O ciclo está na seção 12.2, e o resultado vai para `docs/revisao-historia.md`, com data e commit.
- Ciclo de correção: o agente aponta, a sessão principal propõe, o mesmo agente aprova ou recusa em uma chamada nova. Só então a correção é aplicada e a verificação roda.
- São no máximo três rodadas por assunto. Na história, são cinco. O que sobrar vai para `docs/decisoes.md`, com as opções, e é mostrado ao Arthur no fim da etapa.
- A sessão principal não avalia no lugar de um agente. Se ele não estiver disponível, avise.

## Som
- O Claude não ouve áudio. Um som só fica pronto depois que o Arthur o escolhe na página de escuta, `ferramentas/ouvir.html`. Medida e teste automático não substituem a escolha.

## Cuidados
- `--headless` na Godot não desenha. Captura de tela e desempenho precisam de janela.
- O conector do Blender trava se outro add-on usar a porta 9876.
- Não use o pacote `blender-mcp` do PyPI. O projeto usa o do Blender Lab.
- Versione os arquivos `.import`. Não versione a pasta `.godot/`.
- Em `estudo/`, dê uma dica por vez e não escreva a solução.
- O Arthur está aprendendo PowerShell: ao pedir que ele rode algo, mande um comando curto e explique cada palavra nova.
