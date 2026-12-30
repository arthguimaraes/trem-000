# Mensagens prontas para o Claude Code

Cole uma por vez. Entre uma etapa e outra, use `/clear` para começar com a conversa limpa.

## Etapa 0: ambiente

Antes, faça os passos 1.1 a 1.5 da especificação e deixe o Blender aberto.

```text
Leia CLAUDE.md e as seções 1, 5 e 8 de @ESPECIFICACAO.md. Vamos fazer só a etapa 0.
Primeiro confira o que já está instalado e se o conector do Blender responde de verdade, lendo os objetos da cena aberta. Se faltar algo que eu precise instalar, me mande o comando e espere.
Depois monte a estrutura do projeto, os comandos de verificação e captura, o hook Stop e o teste do cubo do Blender até a Godot.
Termine quando os sete critérios da seção 1.8 passarem. Me mostre a saída de cada comando e a captura do cubo.
```

## Etapa 1: modelos-padrão

```text
/effort high
```

```text
Leia as seções 5, 6 e 7 de @ESPECIFICACAO.md. Vamos fazer a etapa 1.
O alvo é um ambiente realista com personagens estilizados, como na seção 6.1.
Comece por arte/padroes.py, pela biblioteca de doze materiais e por uma cena de luz fixa para as folhas de contato.
Para madeira, couro, tecido e metal, prefira texturas PBR escaneadas com licença CC0, ajustadas à nossa paleta. Use textura procedural só onde ela ficar melhor. Registre tudo em docs/licencas.md. Se um download for bloqueado, me mande o link e a pasta onde devo colocar o arquivo.
Depois faça só a maçaneta, a porta e a luminária, com ficha e script. Abra as imagens, critique o resultado com as quatro perguntas da seção 5.1 e corrija antes de me mostrar. Seja ambicioso no acabamento: chanfros, encaixes, desgaste de uso e proporção de peça real.
Pare nessas três e me mostre as folhas de contato. Só continue com as outras seis quando eu aprovar o estilo.
```

## Etapa 2: sala de prova

```text
Leia as seções 7 e 11 de @ESPECIFICACAO.md. Vamos fazer a etapa 2: meio vagão com as oito tecnologias, usando apenas modelos aprovados.
Comece pelo reflexo planar, que é o maior risco técnico. Faça um protótipo mínimo com a porta aparecendo só no reflexo e meça o custo antes de seguir.
Para cada tecnologia, me mostre uma captura com ela ligada, outra com ela desligada e o critério de aceite atendido. Antes de me mostrar, corrija nesta ordem: iluminação, materiais, proporção. No fim, rode o teste de desempenho e peça ao agente diretor-de-arte uma revisão das capturas.
```

## Etapa 2, segunda parte: bancada de física

```text
Leia a seção 11 de @ESPECIFICACAO.md. Na sala de prova, monte uma bancada com mesa posta, prateleira cheia, poltrona, colchão, caixote de madeira, garrafa e cortina.
Faça uma reação por vez, nesta ordem: objetos soltos com o balanço do trem, freada, couro e colchão que afundam, madeira que quebra com lascas e pó, vidro e louça, poeira na luz.
Para cada uma, me mostre uma sequência de capturas do antes, durante e depois, e o custo por quadro. Compare com o comportamento do material real e corrija exageros antes de seguir.
Termine com os testes da seção 11.11 passando na bancada.
```

## Etapa 3: jogo em blocos cinzas

```text
Leia as seções 2, 3, 4 e 8 de @ESPECIFICACAO.md. Vamos fazer a etapa 3, sem arte final.
Comece pela linha do tempo em dados e pela simulação sem tela, com testes. Depois rotas, perguntas, confrontos, caderneta e finais. Escreva o robô que resolve o caso usando apenas ações do jogador.
Termine quando o robô chegar aos quatro finais e eu puder jogar o ciclo inteiro. Peça ao agente revisor para comparar o resultado com as seções 3 e 4.
```

## Etapas 4 a 9

```text
Leia docs/progresso.md e as seções da etapa [NÚMERO] em @ESPECIFICACAO.md. Me diga em poucas linhas o plano e o maior risco, e execute. Use os modelos aprovados como régua. Termine quando todos os itens dessa etapa em funcionalidades.json tiverem prova, e pare para eu decidir.
```

## Continuar de onde parou

```text
Leia docs/progresso.md e continue a etapa atual.
```

## Passada de detalhe em um carro

Use nas etapas 5 e 6, com o carro já jogável.

```text
Faça a passada de detalhe da seção 11.8 no vagão [NÚMERO]. Capture os mesmos pontos a 3 m, 1 m e 20 cm, liste o que está vazio, repetido ou sem reação e corrija do mais visível para o menos visível.
Seja ambicioso: 15 detalhes com motivo, pelo menos cinco reagindo ao jogador, nenhum copiado de outro carro. Registre em docs/detalhes.md e peça a revisão do diretor-de-arte.
```

## Quando algo ficou com cara de genérico

Cole a captura junto.

```text
Isto parece genérico. Aponte o que causa essa impressão usando a seção 5 da especificação, compare com os modelos aprovados e refaça só o que falhou. Me mostre antes e depois.
```

## Estudo

Use em outra janela do Claude Code.

```text
Vou fazer o exercício [NÚMERO] da seção 10. Me faça uma pergunta para ver o que já sei e me dê uma dica por vez. Não escreva a solução.
```

## Atalhos úteis

| Comando | O que faz |
|---|---|
| `Esc` | Para o que ele está fazendo |
| `Esc` duas vezes, com a caixa vazia | Abre o menu para voltar atrás |
| `/clear` | Começa uma conversa limpa. Use depois de duas correções que não resolveram |
| `/usage` | Mostra quanto do limite você gastou e em quê |
| `/effort high` | Faz ele conferir mais. Gasta mais também |
| `/verify` | Abre o jogo e confere o resultado |
