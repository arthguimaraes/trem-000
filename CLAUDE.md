# Trem 000

Jogo de dedução em primeira pessoa, em Godot 4.8 com modelos do Blender. Responda e documente em português do Brasil.

## Começo de sessão
1. Leia `docs/progresso.md` e o `git log` recente.
2. Leia em `ESPECIFICACAO.md` só as seções da etapa atual, mais a 5, a 6 e a 11.
3. Escolha em `funcionalidades.json` o primeiro item da etapa atual com `"passa": false`.
4. Rode a verificação antes de mexer em algo.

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

## Cuidados
- `--headless` na Godot não desenha. Captura de tela e desempenho precisam de janela.
- O conector do Blender trava se outro add-on usar a porta 9876.
- Não use o pacote `blender-mcp` do PyPI. O projeto usa o do Blender Lab.
- Versione os arquivos `.import`. Não versione a pasta `.godot/`.
- Em `estudo/`, dê uma dica por vez e não escreva a solução.
- O Arthur está aprendendo PowerShell: ao pedir que ele rode algo, mande um comando curto e explique cada palavra nova.
