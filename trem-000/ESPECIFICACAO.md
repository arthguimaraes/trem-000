# Trem 000: especificação

Jogo de dedução em primeira pessoa, para Windows. O jogador investiga um descarrilamento que se repete a cada 20 minutos.

**Contém a solução do mistério (seção 4).** Quem for testar o jogo não deve ler este arquivo.

| Seção | Assunto |
|---|---|
| 1 | Etapa 0: ambiente e conexão com o Blender |
| 2 | Visão do jogo e limites |
| 3 | Mecânicas |
| 4 | História, linha do tempo e provas |
| 5 | Contrato anti-slop |
| 6 | Direção de arte e modelos-padrão |
| 7 | Oito tecnologias visuais obrigatórias |
| 8 | Arquitetura e produção |
| 9 | Etapas e critérios de aceitação |
| 10 | Trilha de estudo do Arthur |
| 11 | Mundo físico e detalhes mínimos |

---

## 1. Etapa 0: ambiente e conexão com o Blender

Fazer no PC com a RTX 4060 Ti. Usar o conector **oficial**, do Blender Lab. Ele tem duas partes: um servidor, que o Claude Code inicia, e um add-on, que fica dentro do Blender. As duas conversam pela porta 9876 do próprio computador.

### 1.1 Instalar os programas

```powershell
winget install Git.Git BlenderFoundation.Blender GodotEngine.GodotEngine astral-sh.uv
```

- `winget` é o instalador de programas do Windows.
- `install` recebe os nomes do que instalar, separados por espaço.
- `uv` baixa e isola programas feitos em Python. É ele que instala o conector.

Feche e abra o PowerShell depois, para ele reconhecer os programas novos. O Blender precisa ser **5.1 ou mais novo**. O projeto usa **Godot 4.8**, edição padrão (sem .NET).

### 1.2 Instalar o servidor do conector

```powershell
uv tool install "git+https://projects.blender.org/lab/blender_mcp.git#subdirectory=mcp"
```

- `uv tool install` instala um programa de Python para uso no terminal.
- `git+https://...` manda baixar do repositório oficial do Blender.
- `#subdirectory=mcp` usa só a pasta `mcp` desse repositório.

**Não use `uvx blender-mcp`.** Esse nome leva a outro projeto, incompatível com o add-on oficial.

### 1.3 Instalar o add-on no Blender

Esta parte é dentro do Blender:

1. `Edit > Preferences > System`: ligue **Allow Online Access**.
2. `Get Extensions > Repositories`: adicione `https://lab.blender.org/`.
3. Procure por **MCP**, instale e ative.
4. Nas opções do add-on, ligue **Auto Start**.
5. Feche e abra o Blender.

Se o repositório não aparecer, abra `blender.org/lab/mcp-server` no navegador e arraste o link de instalação para a janela do Blender. O primeiro arrasto adiciona o repositório; o segundo instala o add-on.

### 1.4 Conferir se o Blender está ouvindo

Com o Blender aberto:

```powershell
Test-NetConnection localhost -Port 9876
```

- `Test-NetConnection` testa se algo responde em um endereço.
- `localhost` é o próprio computador.
- `-Port 9876` é a porta do add-on.

O resultado certo é `TcpTestSucceeded : True`.

### 1.5 Conectar o Claude Code

O arquivo `.mcp.json` deste projeto já aponta para o servidor. Na pasta do projeto:

```powershell
claude
```

Aceite o servidor `blender` quando ele perguntar e digite `/mcp`: deve aparecer conectado. Depois abra um arquivo novo no Blender e peça:

```text
Use o conector do Blender só para leitura e me diga quais objetos existem na cena aberta.
```

A resposta certa cita **Cube, Camera e Light**. "Conectado" sem essa resposta ainda não prova que funciona.

### 1.6 Se der errado

| Sintoma | Correção |
|---|---|
| `uv` não é reconhecido | Feche e abra o PowerShell |
| `TcpTestSucceeded : False` | Blender fechado, add-on desligado ou Allow Online Access desligado |
| Conectado, mas os comandos travam | Outro add-on de MCP usa a mesma porta. Deixe só o oficial e reinicie o Blender |
| Servidor não aparece em `/mcp` | Rode `claude.cmd mcp add -s project blender "--" "$env:USERPROFILE\.local\bin\blender-mcp.exe"` |
| A linha acima diz que já existe | Rode `claude mcp remove -s project blender` e repita |

### 1.7 Segurança

O conector executa Python dentro do Blender, e nada ali impede um código de apagar arquivos. Durante o projeto, abra no Blender somente arquivos da pasta `trem-000`.

### 1.8 Aceitação da etapa 0

- [ ] A leitura da cena devolve Cube, Camera e Light
- [ ] O Claude Code cria um cubo com chanfro, exporta em `.glb` e a Godot mostra esse cubo em uma cena
- [ ] Um script do Blender roda sem interface e gera o mesmo arquivo
- [ ] Um comando único roda todas as verificações do projeto
- [ ] Um comando único abre o jogo, tira uma captura de tela e fecha
- [ ] Os caminhos e as versões reais estão anotados em `docs/ambiente.md`
- [ ] Um hook `Stop` roda a verificação e devolve o trabalho ao Claude Code se ela falhar

---

## 2. Visão do jogo

**Premissa:** o Trem 000 descarrila todas as noites às 3h17. O jogador acorda no vagão-dormitório às 2h57 e tem 20 minutos. Os passageiros são autômatos e repetem o que fizeram na noite do acidente. Um deles sabia que a ponte não aguentaria. Nenhum vagão tem porta de saída.

**Lugar e época:** litoral sul de um Brasil alternativo, março de 1962. O mar subiu e a ferrovia corre sobre um viaduto. A companhia é a fictícia Companhia Férrea Meridional.

**Composição,** da cauda para a frente:

| Carro | O que tem |
|---|---|
| Vagão 1, dormitório | Oito cabines, corredor lateral e rouparia. O jogador acorda na cabine 2; Brandt está na 6 |
| Vagão 2, salão | Balcão polido, poltronas e janelas largas |
| Vagão 3, restaurante | Mesas, cozinha e o calendário da companhia |
| Vagão 4, correio e bagagem | Telégrafo, escaninhos e malas |
| Locomotiva | Cabine de comando, freio e tacógrafo |

A porta de saída que falta fica no vagão 1, ao lado da rouparia.

**Duração:** de 2 a 3 horas na primeira partida.

**Sensação:** estar em uma sala de provas de um processo. Tudo é limpo, pesado e um pouco errado.

### Pilares

1. **O jogador deduz.** O jogo nunca anuncia a conclusão antes dele.
2. **Só o conhecimento passa de um ciclo para o outro.** Não há melhoria, nível ou moeda.
3. **Todo objeto tem função,** no trem ou no caso.
4. **Pouco espaço e muito acabamento.** São cinco carros, sem mundo aberto.

### Fora do escopo

Combate, inventário de fabricação, geração procedural, multijogador, dublagem, versão para console, textos gerados por IA durante o jogo, colecionáveis e árvore de habilidades.

---

## 3. Mecânicas

### 3.1 Tempo

- Um segundo de jogo é um segundo real. O ciclo vai de 2h57 a 3h17.
- O jogador tem um relógio de bolso, consultado com uma tecla. Não há relógio na tela.
- Sentar em uma poltrona adianta o tempo até o próximo acontecimento que o jogador já presenciou.
- O ciclo pode ser reiniciado pelo menu, sem punição.
- Acontecimentos dependem do relógio da simulação, nunca de temporizadores soltos.

### 3.2 Ações

| Ação | Como funciona |
|---|---|
| Observar | Aproxima e gira um objeto. Detalhes úteis estão modelados, e não marcados com brilho |
| Manusear | Pega, apoia, abre, empurra e quebra objetos, conforme a seção 11 |
| Ouvir | Conversas acontecem com ou sem o jogador por perto |
| Perguntar | O jogador escolhe um assunto que já conhece. Não há opção que revele assunto novo |
| Confrontar | O jogador apresenta duas anotações que se contradizem |
| Seguir | Cada autômato tem rota e horários fixos |
| Intervir | Entregar um objeto, bloquear uma passagem ou abrir algo muda o restante daquele ciclo |

### 3.3 Caderneta

Guarda frases ouvidas, objetos vistos e horários, com a origem de cada um. Não escreve conclusões nem mostra porcentagem. O jogador pode ligar duas anotações e escrever um comentário próprio.

### 3.4 A réplica

O trem é uma réplica, montada só com o que os sobreviventes contaram no inquérito. O que ninguém mencionou não foi construído. Isso vira linguagem de jogo:

- Um jornal só tem a manchete, porque foi tudo o que a testemunha lembrou.
- Quando dois depoimentos se contradizem, o objeto aparece com um defeito físico, como duas alças sobrepostas.
- **O reflexo mostra o trem verdadeiro.** À noite as janelas viram espelhos, e nelas aparece o que falta na réplica. A porta de saída está no reflexo desde o primeiro minuto. O jogo não chama atenção para isso.

### 3.5 Ajuda

Se o jogador passar três ciclos sem anotação nova, Dalva comenta um horário em que ele ainda não esteve em certo lugar. Não há marcador de objetivo. Nas opções, existe uma dica explícita, que ele escolhe pedir.

### 3.6 Acessibilidade

Tamanho de texto ajustável, controles remapeáveis, controle físico, sensibilidade, campo de visão, desligar balanço da câmera e reduzir clarões.

---

## 4. História, linha do tempo e provas

### 4.1 Personagens

| Nome | Função | Onde fica | O que esconde |
|---|---|---|---|
| Dalva Reis | Camareira | Vagão 1 | Achou um papel no paletó e guardou. Ninguém perguntou |
| Otávio Brandt | Engenheiro da companhia, cabine 6 | Vagão 1 | Recebeu o aviso sobre a ponte e não o repassou |
| Irene Sampaio | Vendedora de máquinas de costura | Vagão 2 | Nada. O relógio dela atrasa quatro minutos |
| Nicanor Prado | Cozinheiro | Vagão 3 | Uma válvula da cozinha com defeito |
| Celso Prates | Agente do correio e telegrafista | Vagão 4 | Entregou um telegrama de serviço a um passageiro |
| Anselmo Vidal | Maquinista | Locomotiva | Nada. Foi culpado pelo acidente |

O jogador é o autômato-perito do inquérito.

### 4.2 O que aconteceu

A ponte do km 212 tinha um pilar danificado. Brandt assinou a vistoria sem ir até lá. Na noite do acidente, a central mandou o telegrama 47: passar pela ponte a 30 km/h. Celso entregou o papel a Brandt, por ele ser da companhia. Brandt percebeu que a parada levaria a uma nova vistoria e ficou calado. Anselmo entrou na ponte a 90 km/h sem saber de nada, viu o desnível e freou tarde.

O relatório oficial diz que o maquinista dormiu.

### 4.3 Linha do tempo canônica

| Hora | Acontecimento |
|---|---|
| 2h57 | O jogador acorda na cabine 2 |
| 2h58 | Nicanor leva café a Brandt, que está acordado |
| 3h01 | Celso recebe o telegrama 47 |
| 3h03 | Celso atravessa o salão. O relógio de Irene marca 2h59 |
| 3h04 | Celso entrega o telegrama na cabine 6 |
| 3h05 | Celso volta e arranca a tira do registro |
| 3h06 | Brandt manda o paletó para Dalva passar, com o papel no bolso interno |
| 3h09 | Nicanor recolhe a xícara, ainda pela metade |
| 3h10 | Dalva acha o papel e o guarda na gaveta da rouparia |
| 3h12 | A válvula da cozinha solta vapor |
| 3h14 | O trem passa por um sinal apagado |
| 3h16min20s | Anselmo freia |
| 3h17 | Descarrilamento |

Esta tabela é a fonte da verdade. Ela deve existir como dados em `jogo/dados/linha_do_tempo.json`, e nenhum diálogo pode contrariá-la sem ser uma mentira registrada.

### 4.4 Mentiras e erros

| Quem | Diz | Verdade | Como o jogador descobre |
|---|---|---|---|
| Brandt | Dormiu antes das três | Tomou café e recebeu Celso | A xícara, a cama sem marca e os relatos de Nicanor e Irene |
| Celso | Nenhum telegrama chegou | Chegou o 47 | A tira arrancada e a marca no bloco de baixo |
| Irene | Celso passou às 2h59 | Foi às 3h03 | O relógio dela comparado ao do jogador |
| Relatório | O maquinista dormia | Ele freou às 3h16min20s | O disco do tacógrafo |

### 4.5 As quatro provas necessárias

1. **O aviso existiu:** a marca do telegrama 47 no bloco de Celso.
2. **O aviso chegou a Brandt:** o papel na rouparia de Dalva, com o horário em que o paletó foi entregue.
3. **O maquinista estava acordado:** o disco do tacógrafo.
4. **O motivo:** a vistoria tem data de 12 de março, e o calendário do restaurante mostra a linha interditada de 11 a 14.

**Pista falsa:** a válvula da cozinha parece explicar o acidente. O horário a descarta: o vapor sai às 3h12, e a freada só acontece quatro minutos depois.

### 4.6 Acesso por conhecimento

- O carro do correio fica vazio enquanto Celso está fora, das 3h02 às 3h05.
- Dalva abre a gaveta se o jogador perguntar pelo paletó da cabine 6.
- Anselmo abre a locomotiva para quem citar o telegrama 47.

### 4.7 Finais

| Final | Condição | Resultado |
|---|---|---|
| Relatório oficial | Assinar a versão da companhia | O ciclo acaba, a luz da réplica é desligada e Anselmo segue como culpado |
| Relatório recusado | Acusar Brandt sem as quatro provas | A companhia devolve o relatório e o ciclo recomeça |
| Relatório corrigido | As quatro provas ligadas a Brandt | O relatório é aceito, mas ainda não há saída |
| A porta | Depois do relatório corrigido, perguntar a Dalva por onde ela saiu | Ela conta. A porta passa a existir, e o jogador sai |

O inquérito nunca perguntou à camareira por onde ela saiu. Por isso a réplica não tem porta.

**Entregar o telegrama a Anselmo** faz o trem frear a tempo, e ele descarrila mesmo assim: a réplica segue o relatório assinado. Essa cena deve existir, porque mostra que a saída é corrigir o relatório.

**Quem é o jogador:** a assinatura no relatório oficial é a dele. Isso aparece no documento, sem comentário de ninguém.

---

## 5. Contrato anti-slop

"Slop" aqui é qualquer coisa que parece feita sem alguém ter decidido: genérica, exagerada ou incoerente com o resto. As regras abaixo valem para tudo. Uma entrega que as descumpre não está pronta, mesmo com os testes passando.

### 5.1 As quatro perguntas

Antes de aceitar qualquer modelo, sala, som ou tela, responder por escrito na ficha dele:

1. Para que isso serve dentro do trem?
2. Como está preso, ligado ou apoiado?
3. Quem usa, e onde a mão ou o pé gastou a superfície?
4. O que acontece com o jogo se eu remover?

Sem resposta para as três primeiras, o objeto é redesenhado. Se a quarta for "nada", ele sai.

### 5.2 Visual

| Proibido | No lugar |
|---|---|
| Engrenagem, cano ou painel decorativo sem função | Peça que existe em um trem real e está ligada a algo |
| Neon roxo e azul, contraluz laranja e azul | Paleta da seção 6.3 |
| Tudo brilhando, bloom estourado, reflexo de lente | Bloom só em fonte de luz real |
| Sujeira uniforme em tudo | Desgaste onde há contato, água ou atrito |
| Texto falso ou ilegível em placas | Texto real, em português, com conteúdo pensado |
| Textura feita por gerador de imagens | Material procedural ou foto com licença registrada |
| Modelo pronto com estilo diferente | Peça feita com o kit do projeto |
| Quinas perfeitamente vivas | Chanfro físico em toda quina visível |
| Simetria total e objetos espalhados ao acaso | Arrumação de quem trabalha ali |

### 5.3 Jogo

- Nenhuma tarefa de coletar itens, nem minijogo de encaixar canos.
- Nenhum marcador flutuante, brilho em objeto interativo ou aviso de "objetivo atualizado".
- Nenhum susto por barulho repentino.
- Nenhum sistema existe porque outros jogos têm. Cada um precisa servir a um pilar da seção 2.
- Cada ciclo oferece pelo menos dois acontecimentos simultâneos que valem a pena acompanhar.

### 5.4 Interface

- A interface imita os papéis da companhia: ficha, bloco e relatório, com margens e tipografia fixas.
- Sem cartões arredondados, degradê, vidro fosco, emoji ou ícone genérico.
- Duas fontes no projeto inteiro: **Barlow Condensed** para placas e títulos, **Courier Prime** para documentos.
- A tela fica vazia enquanto o jogador anda. Um ponto discreto surge só quando ele olha para algo que pode usar.

### 5.5 Texto

Todos os textos ficam em `jogo/textos/` e passam por `ferramentas/verificar_textos.py` e pela skill `detector-escrita-ia`, incluída no projeto. As regras:

- Uma fala tem até duas frases, salvo exceção justificada na ficha.
- Personagem fala do que viu, fez ou quer. Ninguém explica o tema do jogo.
- Usar "é", "tem" e "há". Cortar "serve como", "representa" e "desempenha um papel".
- Sem "não é apenas X, é Y", sem listas automáticas de três itens e sem frase de efeito no fim.
- Sem gerúndio interpretativo no fim da frase, como "revelando a verdade".
- Sem travessão no meio da fala.
- Horário, número de cabine e nome de objeto são sempre concretos.
- Erros e repetições pertencem ao personagem e são mantidos de propósito.

### 5.6 Vozes

| Personagem | Como fala | Amostra |
|---|---|---|
| Dalva | Anota tudo, se defende antes de ser acusada | "O senhor da seis deixou o paletó comigo. Três e seis. Eu anoto, senão somem com as coisas e a culpa é minha." |
| Brandt | Curto, manda perguntar a outro | "Dormi antes das três. Pergunte à camareira." |
| Irene | Conversa como quem vende | "Meu relógio atrasa quatro minutos. Não mandei arrumar porque já me acostumei." |
| Nicanor | Fala de comida e resmunga | "Café preto, cabine seis. Voltou pela metade. Quem pede café pra dormir?" |
| Celso | Responde rápido demais | "Não chegou nada. Noite parada." |
| Anselmo | Quase não fala | "Eu freei. Escreve isso aí." |

Estas amostras definem o padrão. Falas novas são comparadas com elas.

### 5.7 Revisão

Ao fim de cada etapa, o agente `diretor-de-arte` compara capturas de tela com os modelos-padrão, e o agente `revisor` compara o resultado com esta especificação. Os dois não veem a conversa em que o trabalho foi feito. O Arthur dá a palavra final sobre a aparência.

---

## 6. Direção de arte e modelos-padrão

### 6.1 Alvo visual e referência

**Ambiente realista, personagens estilizados.** Cenário e objetos parecem fotografados. Os autômatos são claramente uma criação de arte. Nenhum humano realista aparece no jogo.

O realismo é buscado nesta ordem: iluminação, materiais, proporção e, por último, quantidade de geometria. Quando uma cena não convence, corrigir a luz e os materiais antes de acrescentar polígonos ou efeitos.

Cada modelo-padrão é comparado com pelo menos três fotos reais do mesmo tipo de peça. As fotos servem de consulta, ficam fora do jogo e têm o endereço anotado na ficha.


Carros de passageiros de aço inox dos anos 1950 e 1960, como os da Budd que rodaram no Brasil: chapa canelada por fora, madeira escura, couro, laminado e metal cromado por dentro. Usar fotos reais para proporção e construção. Não copiar logotipo nem nome de empresa real.

Não é steampunk nem futurista. Se uma peça pareceria estranha em um trem de 1962, está errada. A única exceção são os autômatos.

### 6.2 Medidas fixas

| Item | Medida |
|---|---|
| Escala | 1 unidade = 1 metro |
| Grade de montagem | 0,25 m |
| Carro, por dentro | 20 m x 2,80 m x 2,35 m de altura |
| Corredor do dormitório | 0,80 m |
| Porta interna | 0,65 m x 1,95 m |
| Olhos do jogador | 1,65 m |
| Chanfro | 1 mm em metal fino, 2 mm em móveis, 4 mm em estrutura |
| Densidade de textura | 512 px/m no cenário, 1024 px/m no que o jogador aproxima |

Todas ficam em `arte/padroes.py`. Nenhum script de modelo repete um desses números por conta própria.

### 6.3 Paleta

| Cor | Hex | Uso |
|---|---|---|
| Inox | `#B9BCBA` | Paredes externas, ferragens |
| Jacarandá | `#3B2018` | Painéis e mesas |
| Verde-garrafa | `#1F3A30` | Couro e cortinas |
| Creme | `#D9CDB0` | Teto, papel, esmalte |
| Âmbar | `#E6A24A` | Luz interna |
| Vermelho de sinal | `#A3211C` | Freio, emergência e uma pista por cena, no máximo |
| Azul-noite | `#0E1822` | Exterior |

Luz interna em torno de 2700 K. Luz externa em torno de 7000 K. O vermelho nunca é decoração.

### 6.4 Biblioteca de materiais

São doze materiais, e todo modelo usa somente eles:

`inox_escovado`, `cromo`, `ferro_pintado`, `esmalte`, `jacaranda_verniz`, `laminado`, `couro`, `tecido`, `borracha`, `vidro`, `papel`, `piso_borracha`

- Metálico vale 0 ou 1, sem meio-termo.
- Rugosidade varia por mapa, sem valor chapado.
- Madeira, couro, tecido e metal partem de texturas escaneadas (seção 7.5), ajustadas à paleta.
- Variações de desgaste e umidade são parâmetros do mesmo material, e não materiais novos.
- Criar um 13º material exige aprovação do Arthur.

### 6.5 Modelos-padrão

Estes são feitos primeiro, aprovados pelo Arthur e congelados em `arte/aprovados/`. Tudo o que vier depois é comparado com eles.

1. Porta interna com batente e dobradiça
2. Maçaneta, única em todo o trem
3. Parafuso de fenda e rebite, únicos em todo o trem
4. Luminária de parede
5. Poltrona
6. Janela com moldura e borracha
7. Módulo de parede e módulo de teto
8. Xícara com pires da companhia
9. Placa esmaltada
10. Autômato-base

**Regra de reuso:** se uma peça igual já existe no kit, ela é instanciada. É proibido fazer uma segunda maçaneta "parecida". `arte/manifesto.json` guarda nome, medidas, triângulos, materiais e a assinatura do arquivo de cada modelo aprovado. A verificação falha se um arquivo aprovado mudar. A pasta é bloqueada para edição pelo Claude Code. Quem coloca arquivos nela é o Arthur, com o comando `ferramentas/aprovar.py`, criado na etapa 1.

### 6.6 Autômatos

Todos usam **um único corpo-base** e o mesmo esqueleto. Mudam o rosto, a roupa, a postura e duas peças de uso próprio.

- Rosto de metal esmaltado, com traços pintados à mão, como uma placa antiga. A boca não se move.
- Os olhos são venezianas metálicas com três posições.
- A emoção vem de inclinação da cabeça, ritmo das mãos e pausas.
- As juntas são visíveis e funcionam: cada uma tem eixo e limite de movimento plausíveis.
- Os movimentos são poucos e exatos. Andar, sentar, servir, bater à porta, escrever, passar roupa e frear.

O rosto fixo é uma escolha de estilo, e também evita o ponto em que modelos feitos assim costumam falhar.

### 6.7 Como cada modelo é feito

1. **Ficha** em `arte/fichas/`, com as quatro perguntas da seção 5.1 e a referência real.
2. **Script** em `arte/scripts/`, que gera o modelo a partir de `padroes.py`. O modelo pode ser refeito do zero.
3. **Ajuste fino** com o conector do Blender, olhando a cena. O que mudar volta para o script.
4. **Validação:** escala, normais, malha sem buracos indevidos, materiais permitidos, limite de triângulos.
5. **Folha de contato:** imagem do modelo em quatro ângulos, na mesma luz, ao lado de dois modelos-padrão.
6. **Aprovação** do Arthur para modelos-padrão. Os demais passam pelo `diretor-de-arte`.

---

## 7. Oito tecnologias visuais obrigatórias

Todas precisam estar no jogo final. Cada uma tem um lugar definido, e nenhuma é aplicada em tudo.

### 7.1 Hard surface modeling
- **Onde:** estrutura dos carros, ferragens, locomotiva, autômatos.
- **Como:** volumes limpos, cortes com função, chanfro com normais ponderadas, peças separadas onde seriam separadas na fábrica.
- **Aceite:** nenhuma quina viva nem sombreamento quebrado nas folhas de contato. Toda peça móvel tem eixo.

### 7.2 Clear coat
- **Onde:** esmalte dos rostos e placas, verniz do jacarandá, pintura da locomotiva.
- **Como:** camada `clearcoat` do material da Godot, com rugosidade própria. A camada de baixo continua visível.
- **Aceite:** com uma luz passando, aparecem dois brilhos distintos, o do verniz e o da base. Couro, tecido e papel não usam clear coat.

### 7.3 Planar e wet reflections
- **Planar, onde:** janelas à noite e balcão do salão. Faz parte da mecânica da seção 3.4.
- **Planar, como:** câmera espelhada em um `SubViewport`, em meia resolução. No máximo uma superfície ativa por vez, e só quando visível. Uma camada de visibilidade exclusiva mostra no reflexo o que falta na réplica.
- **Wet, onde:** plataformas entre os carros, piso da cozinha depois das 3h12, vidro com chuva.
- **Wet, como:** máscara de umidade que escurece a base e reduz a rugosidade, mais reflexo de tela e sondas de reflexo.
- **Aceite:** o reflexo planar acompanha a câmera sem atraso nem deslocamento, e a porta aparece nele e não na réplica. No piso, há transição entre seco, úmido e poça.

### 7.4 Detailed geometry
- **Onde:** o que o jogador vê a menos de um metro.
- **Como:** parafusos, costuras, dobradiças e frisos modelados no primeiro plano; detalhe menor vai para o normal map; níveis de detalhe para longe.
- **Aceite:** a silhueta não mostra facetas a 0,5 m. Objetos que o jogador gira resistem a preencher a tela.

### 7.5 PBR textures
- **Onde:** em tudo, pelos doze materiais da seção 6.4.
- **Como:** cor de base, rugosidade, metálico, normal e oclusão. Preferir texturas escaneadas de materiais reais com licença CC0, de fontes como Poly Haven e ambientCG, em 2K; 4K só no que o jogador aproxima. Textura procedural entra onde ficar melhor, como esmalte, sujeira, desgaste e umidade. Cada arquivo é registrado em `docs/licencas.md` com o endereço de origem.
- **Contra repetição:** variar posição, tom e desgaste entre peças vizinhas. O mesmo nó da madeira não aparece duas vezes na mesma vista.
- **Aceite:** os materiais convencem em luz neutra, âmbar e noturna, sem sombra pintada na cor de base.

### 7.6 Emissive bloom
- **Onde:** filamentos, mostradores, sinais da via e brasa do fogão.
- **Como:** emissão com valor calibrado e limiar de bloom que só essas fontes ultrapassam.
- **Aceite:** com o bloom desligado, a cena continua legível. Papel, creme e cromo iluminados não estouram.

### 7.7 God rays
- **Onde:** postes da via que varrem o corredor pelas janelas, sempre nos mesmos horários, e o farol da locomotiva.
- **Como:** luzes com sombra atravessando a névoa volumétrica, recortadas pela moldura das janelas.
- **Aceite:** os raios se movem com a passagem do trem, e alguém parado no caminho os bloqueia. O jogador pode usar um poste para conferir a hora.

### 7.8 Volumetric fog
- **Onde:** neblina sobre a água, vapor da cozinha às 3h12 e ar quase limpo no resto.
- **Como:** névoa volumétrica global muito baixa, com `FogVolume` nos pontos de vapor.
- **Aceite:** o vapor surge da válvula, sobe, se espalha e some. O fundo do corredor continua legível.

### 7.9 Desempenho

| Meta, no carro mais pesado | Valor |
|---|---|
| Placa de referência | RTX 4060 Ti 8 GB |
| 1080p, qualidade alta | média de 60 quadros por segundo e mínimos de 1% acima de 50 |
| Memória de vídeo | até 5 GB |
| Triângulos visíveis | até 1,5 milhão |
| Autômato | até 40 mil triângulos |
| Objeto comum | de 500 a 8 mil triângulos |

Se faltar desempenho, reduzir nesta ordem: resolução do reflexo planar, resolução da névoa, sombras distantes. Nunca remover uma das oito tecnologias.

---

## 8. Arquitetura e produção

### 8.1 Escolhas

| Tema | Decisão | Motivo |
|---|---|---|
| Engine | Godot 4.8, renderizador Forward+ | Cenas em texto, que o Claude Code lê e edita; o modo Compatibility não tem névoa volumétrica |
| Linguagem | GDScript com tipos | Integração direta e testes rápidos |
| Modelos | Blender 5.1 ou mais novo, exportados em `.glb` | Conector oficial |
| Iluminação | Luz estática pré-calculada e poucas luzes dinâmicas | Interiores pequenos e desempenho |
| Textos e horários | Arquivos JSON | Revisão automática e edição sem tocar no código |

**Ponto de revisão da engine:** ao fim da etapa 2, o Arthur compara a sala de prova com o alvo da seção 6.1. Se a imagem não convencer depois de corrigidos luz e materiais, ele decide entre ajustar o estilo e trocar de engine. Depois da etapa 3, a engine não muda.

A versão da Godot fica travada depois da etapa 0. Atualizar exige aprovação.

### 8.2 Pastas

```
trem-000/
  ESPECIFICACAO.md
  CLAUDE.md
  PROMPTS.md
  funcionalidades.json
  arte/        padroes.py, scripts/, fichas/, aprovados/, manifesto.json
  jogo/        projeto da Godot
    dados/     linha do tempo, provas, mentiras
    textos/    falas e documentos
  ferramentas/ verificações em Python
  estudo/      código escrito pelo Arthur
  docs/        ambiente, progresso, decisões, licenças
```

### 8.3 Código

- A **simulação** não conhece a parte visual. Ela roda sem tela e simula um ciclo inteiro em poucos segundos.
- Um único relógio comanda tudo. Pausar, acelerar e reiniciar passam por ele.
- Na simulação lógica, mesmas ações dão o mesmo resultado, e um ciclo gravado pode ser reproduzido. A física visual fica fora dessa garantia (seção 11.1).
- Estado do ciclo e conhecimento do jogador são separados. Reiniciar apaga só o primeiro.
- Dados são validados ao abrir o jogo, e um erro indica arquivo e campo.

### 8.4 Verificações automáticas

- **Solução:** um robô joga os ciclos usando só as ações permitidas e chega aos quatro finais.
- **Lógica:** cada prova pode ser encontrada, e nenhuma acusação errada é aceita.
- **Dados:** toda fala que cita horário bate com a linha do tempo ou está registrada como mentira.
- **Textos:** `ferramentas/verificar_textos.py`.
- **Modelos:** limites, escala, materiais e assinatura dos aprovados.
- **Imagem:** capturas dos mesmos pontos de câmera, comparadas com as referências.
- **Desempenho:** percurso fixo pelo trem, com relatório.

As capturas e os testes de desempenho precisam abrir a janela do jogo. O modo `--headless` da Godot não desenha nada.

### 8.5 Som

Sem voz. A fala usa sons mecânicos curtos, um conjunto por personagem. O trilho marca o ritmo, e a batida muda conforme o carro e a velocidade. Música só na locomotiva e nos finais. Usar sons gravados pelo Arthur ou de licença livre, sempre registrados em `docs/licencas.md`.

---

## 9. Etapas

Uma etapa por vez. Ela termina quando os critérios passam, as evidências foram mostradas e o Arthur aprovou. O detalhe verificável de cada uma está em `funcionalidades.json`.

| Etapa | Entrega | Critério principal | Decisão do Arthur |
|---|---|---|---|
| 0 | Ambiente | Seção 1.8 completa | |
| 1 | Modelos-padrão 1 a 9 e os doze materiais | Folhas de contato coerentes entre si | **Aprovar o estilo** |
| 2 | Sala de prova: meio carro com as oito tecnologias e uma bancada de física | Alvo visual da seção 6.1 atingido, seção 7 aceita e testes da seção 11.11 passando na bancada, dentro das metas | **Aprovar a imagem** |
| 3 | Jogo completo em blocos cinzas, com relógio, rotas, falas e provas | O robô chega aos quatro finais | **Jogar e dizer se a dedução funciona** |
| 4 | Autômato-base, Dalva e Brandt | Todos os movimentos, sem peça atravessando peça | **Aprovar os autômatos** |
| 5 | Vagão 1 final | De 5 a 10 minutos com qualidade de jogo pronto, física e passada de detalhe incluídas | **Seguir, ajustar ou parar** |
| 6 | Vagões 2, 3 e 4 e a locomotiva | Mesmo padrão do vagão 1, com 15 detalhes registrados por carro | |
| 7 | Descarrilamento, som e finais | A sequência funciona com o jogador em qualquer carro | |
| 8 | Menus, opções, salvamento e acessibilidade | Seção 3.6 completa | |
| 9 | Teste com três pessoas e versão final `.exe` | Pelo menos duas resolvem o caso sem ajuda externa | **Publicar** |

A etapa 3 vem antes da arte dos vagões de propósito. Descobrir que o mistério não funciona custa pouco com blocos cinzas e muito com o trem pronto.

---

## 10. Trilha de estudo do Arthur

Escrita por ele, em Python, na pasta `estudo/`. O Claude Code dá uma dica por vez, pergunta e revisa, mas **não escreve a solução**. Os exercícios não travam o projeto.

1. Ler `linha_do_tempo.json` e imprimir o que acontece em um horário digitado.
2. Achar dois acontecimentos em que o mesmo personagem está em lugares diferentes no mesmo minuto.
3. Somar os triângulos de cada carro a partir de `manifesto.json` e avisar quando passar do limite.
4. Script do Blender que cria uma prateleira com medidas de `padroes.py`.
5. A mesma prateleira com número de divisórias escolhido e chanfro. Se passar na validação, entra no jogo.

Antes de cada exercício, ele tenta explicar com as próprias palavras o que o anterior fazia.

---

## 11. Mundo físico e detalhes mínimos

O trem reage ao toque, ao peso e ao movimento. Tudo desta seção é obrigatório e segue o contrato da seção 5: a reação precisa ter o tamanho certo para o material, sem exagero.

### 11.1 Regra que protege o mistério

Física não se repete de forma idêntica entre dois ciclos. Por isso:

- Horários, falas, rotas e provas dependem da **simulação lógica**, e nunca da posição de um corpo físico.
- Uma prova que caiu ou foi empurrada continua acessível. Se sair do carro ou ficar presa, volta para um ponto seguro fora da vista do jogador.
- O robô da seção 8.4 resolve o caso com a física ligada e com ela desligada.
- Às 2h57, tudo volta ao estado inicial: posição, marcas, amassados e peças quebradas.

### 11.2 Objetos soltos

- Todo objeto que uma pessoa conseguiria pegar com a mão é um corpo físico: louça, talheres, garrafas, livros, malas, cinzeiros, caixas, ferramentas.
- Massa, centro de gravidade e atrito têm valor real. Uma garrafa cheia tomba diferente de uma vazia.
- O jogador pega, gira, apoia e solta. O peso muda a velocidade da mão. Não há arremesso com força de super-herói.
- Gavetas, portas, cortinas, tampas e alavancas têm eixo, curso, batente e resistência.
- Objetos em repouso ficam dormindo na física e acordam com toque ou solavanco.
- Prateleiras e mesas têm a borda de contenção que existe em trens reais. Ela segura no balanço comum e não segura na freada.

### 11.3 O trem mexe em tudo

O trem fica parado na cena e o exterior passa por ele. Balanço, curva e freada chegam aos objetos como mudança na direção e na força da gravidade do carro.

| Momento | Reação |
|---|---|
| Velocidade constante | Líquido oscila, talher vibra, cabide balança, porta mal fechada bate |
| Emenda do trilho | Toque curto, no mesmo ritmo do som |
| Curva | Objetos escorregam alguns milímetros; cortina se afasta da parede |
| 3h16min20s, freada | O que está solto corre para a frente do trem |
| 3h17, descarrilamento | Prateleiras esvaziam, vidros quebram, móveis presos resistem até o limite |

### 11.4 Superfícies que cedem

| Superfície | Reação à pressão | Volta ao normal |
|---|---|---|
| Couro da poltrona | Afunda sob o peso e forma dobras perto da costura | Em cerca de 5 segundos, com marca leve por mais tempo |
| Colchão e travesseiro | Afundam no formato do corpo | Só quando alguém arruma |
| Tapete e tecido | Fibra deita no sentido do toque | Em cerca de 1 minuto |
| Cortina | Move com a mão, com a passagem de alguém e com a curva | Na hora |
| Papel | Dobra, amassa e guarda a marca da escrita | Não volta |
| Metal fino, como lata e bandeja | Amassa em batida forte | Não volta |
| Borracha de janela e porta | Comprime ao fechar | Na hora |
| Vidro embaçado | Dedo e mão deixam marca; a água escorre dela | Quando embaça de novo |

**Como fazer:** mapa de pressão por superfície, que desloca a malha e corrige as normais no shader, com vários contatos ao mesmo tempo. Dobras maiores são formas modeladas e misturadas conforme a pressão. `SoftBody3D` só em até duas cortinas próximas do jogador. A malha dessas peças já nasce com divisões suficientes.

**Aceite:** a deformação acompanha o corpo que pressiona, tem limite, não atravessa a estrutura do móvel e aparece também na luz e no reflexo.

### 11.5 Objetos que quebram

| Material | Como quebra | Partículas e resto |
|---|---|---|
| Madeira | Racha no sentido do veio e solta lascas compridas; o miolo é claro e sem verniz | Farpas, serragem e pó que descem devagar |
| Vidro | Trinca primeiro e depois solta cacos de tamanhos variados | Estilhaço fino que brilha só na luz |
| Louça | Poucos pedaços grandes e alguns pequenos | Pó branco curto, no ponto da batida |
| Lâmpada | Estoura e apaga a luz que ela emitia | Faísca breve no filamento |
| Papel e tecido | Rasgam na borda já gasta | Fibras |
| Metal | Amassa ou solta o rebite. Não se parte na mão | Lasca de tinta ou esmalte |

- Os pedaços são cortados antes, no Blender, com superfície interna própria. Essa superfície é um parâmetro do material, e não um 13º material.
- O dano depende da massa e da velocidade da batida. Há três estágios: marca, trinca e quebra.
- Os pedaços são corpos físicos e fazem som ao cair e ao serem pisados. Eles ficam no chão até o fim do ciclo.
- Quebram: louça, copos, garrafas, lâmpadas, vidros internos, caixotes, prateleiras e painéis finos de madeira.
- Estrutura, portas principais e janelas externas só quebram no descarrilamento. Antes disso, uma batida deixa marca e som.
- Passageiros ouvem. Quebrar uma garrafa faz alguém próximo ir olhar, e isso pode servir para tirar um personagem do lugar.

### 11.6 Partículas

| Tipo | Quando aparece |
|---|---|
| Poeira no ar | Só dentro de um feixe de luz. Desloca-se quando alguém passa |
| Poeira de superfície | Ao mover algo parado há muito tempo. Fica o contorno limpo do objeto |
| Vapor e respiração | Xícara quente, cozinha às 3h12 e plataforma entre os carros |
| Água | Chuva no vidro, respingo nas plataformas, gotas da mão molhada |
| Fumaça e cinza | Cigarro no cinzeiro e fogão |
| Faísca | Rodas na freada e fio rompido |
| Lascas e cacos | Seção 11.5 |

Partículas recebem a luz da cena, colidem com o piso quando são visíveis de perto e somem por repouso, sem desaparecer de repente. Poeira constante flutuando na tela inteira é proibida.

### 11.7 Física que conta a história

- **A cama de Brandt não tem marca.** Ele diz que dormiu antes das três, mas o colchão está liso. O assento ao lado da janela está fundo. Isso reforça a contradição da seção 4.4 e não substitui nenhuma das quatro provas.
- **A marca do telegrama 47** no bloco de Celso é a pressão do lápis. O jogador a vê ao inclinar o bloco contra a luz.
- **O contorno na poeira** da rouparia mostra que a gaveta foi aberta há pouco.
- **A freada** move os objetos antes do descarrilamento. Quem estiver em qualquer carro percebe que alguém tentou parar o trem.

### 11.8 Passada de detalhe

Cada carro recebe uma passada própria, depois de estar jogável. O trabalho é olhar o mesmo lugar a três distâncias:

- **3 metros:** a composição faz sentido e o uso do lugar é claro.
- **1 metro:** encaixes, fixações, desgaste e objetos pessoais.
- **20 centímetros:** costura, parafuso, borda gasta, letra impressa, resto no fundo da xícara.

Para cada carro, registrar em `docs/detalhes.md` pelo menos **15 detalhes**, com captura e motivo. Cinco precisam reagir ao jogador. Exemplos do nível esperado:

- O café na xícara de Brandt se inclina com a curva e deixa um anel seco na borda.
- O parafuso da luminária da cabine 6 está torto, porque foi trocado com pressa.
- A ficha de Dalva tem marca de polegar no canto em que ela vira a página.
- As malas no bagageiro encostam uma na outra e a pilha se acomoda na curva.
- O verniz da mesa está fosco só onde os braços apoiam.

Repetir o mesmo detalhe em outro carro não conta. Detalhe que não resiste às quatro perguntas da seção 5.1 também não.

### 11.9 Som do contato

Cada material tem som de toque, arrasto, batida e quebra, com volume conforme a força e pelo menos quatro variações. Objeto que se move sem som, ou vidro que soa como madeira, é erro.

### 11.10 Limites de desempenho

| Item | Limite, no carro mais pesado |
|---|---|
| Corpos físicos acordados | 150 em jogo normal, 400 no descarrilamento |
| Custo da física por quadro | até 3 ms em jogo normal |
| Partículas visíveis | 20 mil em jogo normal, 60 mil no descarrilamento |
| Superfícies deformando ao mesmo tempo | 8 |
| Quadros por segundo no descarrilamento | mínimo de 45 |

Carros sem jogador congelam a física e guardam o estado. Se passar do limite, reduzir primeiro a quantidade de partículas distantes e depois os cacos pequenos. Não remover a interação.

### 11.11 Testes

- Uma mesa posta e uma prateleira cheia passam 20 minutos no balanço comum sem nada cair, tremer sozinho ou atravessar o apoio.
- A mesma cena, na freada, joga os objetos soltos para a frente do trem.
- Cem reinícios seguidos devolvem todos os objetos ao lugar, sem acumular pedaços nem memória.
- O jogador tenta prender, empilhar, prensar na porta e jogar objetos para fora. Nenhuma prova se perde.
- Vídeo curto ou sequência de capturas para cada linha das tabelas 11.4 e 11.5.
