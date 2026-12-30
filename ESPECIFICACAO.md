# Trem 000: especificação

Jogo de dedução em primeira pessoa, para Windows. O jogador investiga um descarrilamento que se repete a cada 20 minutos.

**Dois Arthur neste arquivo.** Quando o texto fala em aprovar, decidir, testar ou estudar, é o Arthur dono do projeto. Na história e nas mecânicas, é o personagem Arthur Blake.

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
| 12 | Revisão da história e profundidade dos personagens |
| 13 | Equipe de agentes |
| 14 | Música e efeitos sonoros |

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

**Premissa:** o Trem 000 descarrila todas as noites às 3h17. Arthur acorda no vagão-dormitório às 2h57 e tem 20 minutos. Os passageiros são autômatos e repetem o que fizeram na noite do acidente. Um deles sabia que a ponte não aguentaria. Nenhum vagão tem porta de saída.

**Lugar e época:** costa do Maine, em uns Estados Unidos alternativos, março de 1962. O mar subiu e a ferrovia corre sobre um viaduto. Faz frio, chove e há neblina.

**Nomes de lugar,** todos fictícios: a companhia é a **Gray Coast Railway**; a ponte do acidente é a **Mercy Bridge**; o trem saiu de **Port Alden** e nunca chega a **Saint Claire**.

**Protagonistas:** **Arthur Blake**, o inspetor controlado pelo jogador, e **Ana Cole**, a camareira.

**Idioma:** falas, caderneta e documentos longos em português. Placas e impressos curtos em inglês, com legenda quando o jogador olha.

**Composição,** da cauda para a frente:

| Carro | O que tem |
|---|---|
| Vagão 1, dormitório | Oito cabines (a 5 só aparece depois de uma prova), corredor lateral e rouparia. Arthur Blake acorda na cabine 2; Victor está na 6 |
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

O trem é uma réplica, montada com os depoimentos do inquérito e os objetos recolhidos dos destroços. O que não aparece em nenhum dos dois não foi construído. Isso vira linguagem de jogo:

- Um jornal só tem a manchete, porque foi tudo o que a testemunha lembrou.
- Quando dois depoimentos se contradizem, o objeto aparece com um defeito físico, como duas alças sobrepostas.
- **O reflexo mostra o trem verdadeiro.** À noite as janelas viram espelhos, e nelas aparece o que falta na réplica. A porta de saída está no reflexo desde o primeiro minuto. O jogo não chama atenção para isso.

### 3.5 Ajuda

Se o jogador passar três ciclos sem anotação nova, Ana comenta um horário em que ele ainda não esteve em certo lugar. Não há marcador de objetivo. Nas opções, existe uma dica explícita, que ele escolhe pedir.

### 3.6 Acessibilidade

Tamanho de texto ajustável, controles remapeáveis, controle físico, sensibilidade, campo de visão, desligar balanço da câmera e reduzir clarões.

---

## 4. História, linha do tempo e provas

### 4.1 Personagens

| Nome | Função | Onde fica | O que esconde |
|---|---|---|---|
| **Arthur Blake** | Inspetor do inquérito. É o jogador | Cabine 2 | Já investigou este caso e assinou o relatório falso |
| **Ana Cole** | Camareira | Vagão 1 | Achou um papel no paletó e guardou. Ninguém perguntou |
| Victor Hale | Engenheiro da companhia, cabine 6 | Vagão 1 | Recebeu o aviso sobre a ponte e não o repassou |
| Nora Bell | Vendedora de máquinas de costura | Vagão 2 | Embarcou para confrontar Victor. O relógio dela atrasa quatro minutos |
| Leo Grant | Cozinheiro | Vagão 3 | Uma válvula da cozinha com defeito |
| Tom Reed | Agente do correio e telegrafista | Vagão 4 | Entregou um telegrama de serviço a um passageiro |
| Frank Boyd | Maquinista | Locomotiva | Nada. Morreu no acidente e levou a culpa |
| Ben Bell | Irmão de Nora | Só em cartas e documentos | Morreu no conserto da Mercy Bridge, em fevereiro |

**Arthur e Ana são os protagonistas e os únicos brasileiros.** Ela é de Santos e trabalha na ferrovia há quatro anos. Ele é do Recife. Ana percebe isso na primeira conversa e passa a falar português com ele. Os outros passageiros não entendem o que os dois dizem. Não há romance entre eles.

### 4.2 O que aconteceu

A Mercy Bridge tinha um pilar danificado. Em fevereiro, Ben Bell morreu tentando consertá-lo, depois de avisar Victor por carta que a ponte não aguentaria. A companhia tratou a morte como descuido do operário. Em março, Victor assinou a vistoria sem ir até lá.

Na noite do acidente, a central mandou o telegrama 47: passar pela ponte a 20 milhas por hora. Tom entregou o papel a Victor, por ele ser da companhia. Victor percebeu que a parada levaria a uma nova vistoria e ficou calado. Frank entrou na ponte a 55 milhas por hora sem saber de nada, viu o desnível e freou tarde.

O relatório oficial diz que Frank dormiu. Arthur descobriu a verdade no primeiro inquérito e assinou mesmo assim.

### 4.3 Linha do tempo canônica

| Hora | Acontecimento |
|---|---|
| 2h57 | Arthur acorda na cabine 2 |
| 2h58 | Leo leva café a Victor, que está acordado |
| 3h01 | Tom recebe o telegrama 47 |
| 3h03 | Tom atravessa o salão. O relógio de Nora marca 2h59 |
| 3h04 | Tom entrega o telegrama na cabine 6 |
| 3h05 | Tom volta e arranca a tira do registro |
| 3h06 | Victor manda o paletó para Ana passar, com o papel no bolso interno |
| 3h07 | Nora bate na cabine 6, ninguém abre, e ela volta ao salão |
| 3h09 | Leo recolhe a xícara, ainda pela metade |
| 3h10 | Ana acha o papel e o guarda na gaveta da rouparia |
| 3h12 | A válvula da cozinha solta vapor |
| 3h14 | O trem passa por um sinal apagado |
| 3h16min20s | Frank freia |
| 3h17 | Descarrilamento |

Esta tabela é a fonte da verdade. Ela deve existir como dados em `jogo/dados/linha_do_tempo.json`, e nenhum diálogo pode contrariá-la sem ser uma mentira registrada.

### 4.4 O corpo segue os vestígios, a fala segue o depoimento

A réplica foi montada com duas fontes: objetos recolhidos dos destroços e depoimentos do inquérito. Os movimentos dos autômatos vêm dos objetos. As falas vêm dos depoimentos. Por isso eles **fazem a verdade e dizem a mentira**.

| Quem | Diz | Faz ou fez | Como o jogador descobre |
|---|---|---|---|
| Victor | Dormiu antes das três | Tomou café e recebeu Tom | A xícara, a cama sem marca e os relatos de Leo e Nora |
| Tom | Nenhum telegrama chegou | Chegou o 47 | A tira arrancada e a marca no bloco de baixo |
| Nora | Tom passou às 2h59 | Foi às 3h03 | O relógio dela comparado ao do jogador |
| Nora | Não saiu do salão | Bateu na cabine 6 às 3h07 | Segui-la, ou a anotação de Ana |
| Frank | "Eu dormi" | Freou às 3h16min20s | O disco do tacógrafo |

**Frank** morreu e não depôs. A fala dele foi tirada do relatório oficial. Depois que o jogador mostra o disco do tacógrafo, ele diz pela primeira vez: "Eu freei."

**Ana** sobreviveu, mas o depoimento dela não foi colhido. O relatório traz uma linha: "Camareira: não ouvida. Fala português. Sem tradutor." Arthur fala português e estava na sala. Como não há depoimento para repetir, Ana é a única sem roteiro:

- **Ciclos 1 e 2:** cumpre a rotina e parece igual aos outros.
- **A partir do 3º:** estranha perguntas repetidas e lembra pedaços do ciclo anterior.
- **Depois da segunda prova:** lembra de tudo, muda de lugar por conta própria e ajuda quando o jogador pede.

A memória de Ana conta como conhecimento, e não é apagada no reinício.

### 4.5 As quatro provas e o que cada uma muda no trem

As provas podem ser achadas em qualquer ordem. Cada uma corrige a réplica com **uma** mudança grande, visível no ciclo seguinte.

| Prova | Onde está | O que muda no trem |
|---|---|---|
| **O aviso existiu** | Marca do telegrama 47 no bloco de Tom | O jornal do salão, que só tinha manchete, ganha a notícia inteira sobre a Mercy Bridge |
| **O aviso chegou a Victor** | Papel na rouparia de Ana, com o horário do paletó | A cabine 5, que era uma parede lisa, passa a existir. É a de Nora e guarda as cartas de Ben |
| **O maquinista estava acordado** | Disco do tacógrafo | O retrato de Frank na locomotiva ganha rosto, e a fala dele muda |
| **O motivo** | A vistoria tem data de 12 de março; o calendário do restaurante mostra a linha interditada de 11 a 14 | A ponte lá fora, antes escondida na neblina, aparece com o pilar quebrado |

As cartas de Ben reforçam o motivo. O jogador consegue terminar o caso sem elas.

### 4.6 Ordem das suspeitas

O jogo não força um caminho, mas a facilidade de acesso conduz a suspeita nesta ordem:

1. **Frank:** o relatório oficial, entregue no começo, diz que ele dormiu.
2. **Leo:** a válvula solta vapor às 3h12. O horário o descarta, porque a freada só acontece quatro minutos depois.
3. **Nora:** leva plantas da ponte na maleta de costura, mente que não saiu do salão e tem raiva de Victor. As cartas de Ben explicam tudo.
4. **Tom:** esconde o telegrama por medo de perder o emprego.
5. **Victor:** o único que sabia do aviso, da ponte e da vistoria.

### 4.7 Arthur já esteve aqui

Há quatro anotações com a letra de Arthur escondidas no trem, uma em cada vagão. O jogador reconhece a letra porque é a mesma da caderneta. Elas mostram que o primeiro inquérito também chegou a Victor. A última diz:

> "Assinei. Disseram que Frank já estava morto e que não fazia diferença."

A assinatura no relatório oficial é a dele. Nenhum personagem comenta. O jogador é a réplica do inspetor, colocada no trem porque o nome dele também está no processo.

### 4.8 Acesso por conhecimento

- O carro do correio fica vazio enquanto Tom está fora, das 3h02 às 3h05.
- Ana abre a gaveta se Arthur perguntar pelo paletó da cabine 6.
- Frank abre a locomotiva para quem citar o telegrama 47.
- A cabine 5 só existe depois da prova do paletó.

### 4.9 Finais

| Final | Condição | Resultado |
|---|---|---|
| Relatório oficial | Assinar de novo a versão da companhia | O ciclo acaba, a luz da réplica é desligada e Frank segue como culpado |
| Relatório recusado | Acusar Victor sem as quatro provas, ou acusar outra pessoa | A companhia devolve o relatório e o ciclo recomeça |
| Relatório corrigido | As quatro provas ligadas a Victor | Arthur risca a própria assinatura antiga e assina o novo. O relatório é aceito, mas ainda não há saída |
| A porta | Depois do relatório corrigido, perguntar a Ana por onde ela saiu | Ela conta, em português. A porta passa a existir, e os dois saem |

O inquérito nunca perguntou à camareira por onde ela saiu. Por isso a réplica não tem porta. A peça original foi para o mar e não está entre os destroços.

**Entregar o telegrama a Frank** faz o trem frear a tempo, e ele descarrila mesmo assim: a réplica segue o relatório assinado. Essa cena deve existir, porque mostra que a saída é corrigir o relatório.

### 4.10 Itens a acrescentar em `funcionalidades.json`

| Etapa | Descrição | Verificação |
|---|---|---|
| 3 | Corpo e fala seguem fontes diferentes | As cinco linhas da tabela 4.4 podem ser observadas e confrontadas |
| 3 | Ana lembra dos ciclos | Três estágios, sem perda ao reiniciar ou carregar um jogo salvo |
| 3 | Cada prova muda o trem | Testar as 24 ordens possíveis das quatro provas |
| 3 | Suspeita de Nora se resolve | O caso termina com e sem as cartas de Ben |
| 3 | Quatro anotações de Arthur | Uma por vagão, mesma letra da caderneta |
| 3 | História revisada e personagens aprovados | Seção 12.6 completa, antes dos outros itens da etapa |
| 6 | Versões antes e depois de cada mudança | Capturas dos quatro pares, no mesmo ponto de câmera |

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
| Texto falso ou ilegível em placas | Texto real, no idioma definido na seção 2, com conteúdo pensado |
| Textura feita por gerador de imagens | Material procedural ou foto com licença registrada |
| Modelo pronto com estilo diferente | Peça feita com o kit do projeto |
| Borda serrilhada, tracejada ou cintilando | Correção na causa, conforme a seção 7.10 |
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
| Ana | Anota tudo, se defende antes de ser acusada | "O senhor da seis deixou o paletó comigo. Três e seis. Eu anoto, senão somem com as coisas e a culpa é minha." |
| Victor | Curto, manda perguntar a outro | "Dormi antes das três. Pergunte à camareira." |
| Nora | Conversa como quem vende | "Meu relógio atrasa quatro minutos. Não mandei arrumar porque já me acostumei." |
| Leo | Fala de comida e resmunga | "Café preto, cabine seis. Voltou pela metade. Quem pede café pra dormir?" |
| Tom | Responde rápido demais | "Não chegou nada. Noite parada." |
| Frank | Quase não fala | Antes do tacógrafo: "Eu dormi." Depois: "Eu freei. Escreve isso aí." |
| Ana, mais tarde | Fala português com Arthur, desconfiada e direta | "O senhor já me perguntou isso. Ontem, eu acho. Ou hoje." |
| Arthur | Só nas anotações e perguntas. Seco, sem se desculpar | "Assinei. Disseram que Frank já estava morto e que não fazia diferença." |

Estas amostras definem o padrão. Falas novas são comparadas com elas.

### 5.7 Revisão

Ao fim de cada etapa, os agentes da seção 13 avaliam o trabalho, cada um na sua área. Eles não veem a conversa em que ele foi feito. O Arthur dá a palavra final sobre a aparência.

---

## 6. Direção de arte e modelos-padrão

### 6.1 Alvo visual e referência

**Ambiente realista, personagens estilizados.** Cenário e objetos parecem fotografados. Os autômatos são claramente uma criação de arte. Nenhum humano realista aparece no jogo.

O realismo é buscado nesta ordem: iluminação, materiais, proporção e, por último, quantidade de geometria. Quando uma cena não convence, corrigir a luz e os materiais antes de acrescentar polígonos ou efeitos.

Cada modelo-padrão é comparado com pelo menos três fotos reais do mesmo tipo de peça. As fotos servem de consulta, ficam fora do jogo e têm o endereço anotado na ficha.


Carros de passageiros de aço inox dos anos 1950 e 1960, como os da Budd que rodaram nos Estados Unidos: chapa canelada por fora, madeira escura, couro, laminado e metal cromado por dentro. Usar fotos reais para proporção e construção. Não copiar logotipo nem nome de empresa real.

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
8. Xícara com pires da companhia, com o nome Gray Coast Railway
9. Placa esmaltada, em inglês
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

Se faltar desempenho, reduzir nesta ordem: resolução do reflexo planar, resolução da névoa, sombras distantes. Nunca remover uma das oito tecnologias nem o antisserrilhado da seção 7.10.

### 7.10 Antisserrilhado

**Nenhuma borda serrilhada, tracejada ou cintilando, parada ou em movimento, em nenhum lugar do jogo.** Vale para cenário, reflexos, sombras, partículas, placas, interface e menus. Faz parte do acabamento, e não é um efeito opcional.

O antisserrilhado da tela resolve só parte do problema. Cada causa tem a própria correção:

| Causa | Como aparece | Correção |
|---|---|---|
| Borda de geometria | Escadinha em portas, janelas e pés de móveis | MSAA 3D em 4x, com SMAA por cima. Testar 8x e TAA |
| Friso ou chanfro mais fino que um pixel | Linha clara tracejada nas quinas | Níveis de detalhe feitos à mão, em que o friso fino vira textura à distância. Normais ponderadas no chanfro |
| Brilho em metal, verniz e cromo | Pontos que piscam quando a câmera anda | Limitador de rugosidade da Godot, e variação das normais somada à rugosidade nos mapas menores |
| Textura listrada ou com grão | Ondas e ruído no piso, grelhas e tecido | Mipmaps em todas as texturas e filtro anisotrópico em 16x |
| Letras de placas e papéis | Texto vira ruído de longe | Versão da placa com textura e mipmaps à distância |
| Recorte transparente | Borda dura em grelha, cortina e folha | Alpha to coverage, ou geometria no lugar do recorte |
| Reflexo planar | Janela lisa com reflexo serrilhado | Antisserrilhado próprio no `SubViewport` do reflexo, que não herda o da tela |
| Sombra | Degraus na borda da sombra | Resolução e filtro suaves; luz principal com sombra mais fina |
| Degradê escuro | Faixas no céu e na neblina | Debanding ligado |
| Interface | Texto e linhas com degraus | Fontes MSDF ou no tamanho exato, linhas alinhadas ao pixel |

**Escolha do método.** Comparar na sala de prova, com a câmera parada, andando e com o balanço do trem: MSAA 4x com SMAA, MSAA 8x e TAA. TAA só entra se não deixar rastro em postes, chuva, partículas, vapor e autômatos, nem borrar textos. Nitidez artificial não pode criar contorno claro.

**Regras de produção:**
- As configurações ficam gravadas no projeto e valem para o jogo, para o `.exe` e para todas as ferramentas de captura.
- A simplificação automática de malha continua desligada onde estraga frisos. Nesses modelos, os níveis de detalhe são feitos no script do Blender.
- Um problema é corrigido na causa. Borrar a tela inteira para esconder serrilhado é proibido.
- O menu de opções oferece qualidade do antisserrilhado, mas nunca "desligado" por padrão.
- Se faltar desempenho, a ordem da seção 7.9 vale antes de reduzir o antisserrilhado. O mínimo aceito é MSAA 4x com SMAA, ou resultado visual igual ou melhor.

**Peças já aprovadas.** Se a causa estiver no modelo, preparar a correção com imagem de antes e depois e pedir nova aprovação ao Arthur. A aparência de perto não muda.

**Aceite,** em 1080p e em 1440p, no jogo e no `.exe`:
- [ ] Capturas a 100% e ampliadas em 300% de dez pontos por carro, sem escada nem linha tracejada
- [ ] Sequência de 30 quadros com a câmera andando devagar e outra com o balanço do trem, sem cintilar
- [ ] Os mesmos testes no reflexo da janela, no piso molhado, nas sombras e nas grelhas
- [ ] Placas sem ruído a 1, 3 e 8 metros
- [ ] Menus, caderneta e legendas sem degraus
- [ ] Custo medido em milissegundos e metas da seção 7.9 mantidas

O `diretor-de-arte` abre as ampliações, e não só a imagem inteira. O `artista-tecnico` aponta a causa de cada falha pela tabela acima.

**Acrescentar em `funcionalidades.json`:**

| Etapa | Categoria | Descrição | Verificação |
|---|---|---|---|
| 2 | visual | Antisserrilhado sem falhas na sala de prova | Aceite da seção 7.10 completo, com a comparação dos métodos |
| 6 | visual | Antisserrilhado em todos os carros | Aceite da seção 7.10 em cada carro |
| 9 | visual | Antisserrilhado no `.exe` final | Aceite da seção 7.10 no executável |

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

As capturas usam as mesmas configurações de qualidade do jogo, com o antisserrilhado ligado. As capturas e os testes de desempenho precisam abrir a janela do jogo. O modo `--headless` da Godot não desenha nada.

### 8.5 Som

Sem voz. A fala usa sons mecânicos curtos, um conjunto por personagem. O trilho marca o ritmo, e a batida muda conforme o carro e a velocidade. A música é pouca e segue a seção 14.6. Origem, produção e aprovação dos sons estão na seção 14.

---

## 9. Etapas

Uma etapa por vez. Ela termina quando os critérios passam, as evidências foram mostradas e o Arthur aprovou. O detalhe verificável de cada uma está em `funcionalidades.json`.

| Etapa | Entrega | Critério principal | Decisão do Arthur |
|---|---|---|---|
| 0 | Ambiente | Seção 1.8 completa | |
| 1 | Modelos-padrão 1 a 9 e os doze materiais | Folhas de contato coerentes entre si | **Aprovar o estilo** |
| 2 | Sala de prova: meio carro com as oito tecnologias e uma bancada de física | Alvo visual da seção 6.1 atingido, seção 7 aceita, incluindo a 7.10, e testes da seção 11.11 passando na bancada, dentro das metas | **Aprovar a imagem** |
| 3 | Jogo completo em blocos cinzas, com relógio, rotas, falas e provas | Seção 12.6 completa antes de começar; o robô chega aos quatro finais | **Jogar e dizer se a dedução funciona** |
| 4 | Autômato-base, Ana e Victor | Todos os movimentos, sem peça atravessando peça | **Aprovar os autômatos** |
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

- **A cama de Victor não tem marca.** Ele diz que dormiu antes das três, mas o colchão está liso. O assento ao lado da janela está fundo. Isso reforça a contradição da seção 4.4 e não substitui nenhuma das quatro provas.
- **A marca do telegrama 47** no bloco de Tom é a pressão do lápis. O jogador a vê ao inclinar o bloco contra a luz.
- **O contorno na poeira** da rouparia mostra que a gaveta foi aberta há pouco.
- **A freada** move os objetos antes do descarrilamento. Quem estiver em qualquer carro percebe que alguém tentou parar o trem.

### 11.8 Passada de detalhe

Cada carro recebe uma passada própria, depois de estar jogável. O trabalho é olhar o mesmo lugar a três distâncias:

- **3 metros:** a composição faz sentido e o uso do lugar é claro.
- **1 metro:** encaixes, fixações, desgaste e objetos pessoais.
- **20 centímetros:** costura, parafuso, borda gasta, letra impressa, resto no fundo da xícara.

Para cada carro, registrar em `docs/detalhes.md` pelo menos **15 detalhes**, com captura e motivo. Cinco precisam reagir ao jogador. Exemplos do nível esperado:

- O café na xícara de Victor se inclina com a curva e deixa um anel seco na borda.
- O parafuso da luminária da cabine 6 está torto, porque foi trocado com pressa.
- A ficha de Ana tem marca de polegar no canto em que ela vira a página.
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

---

## 12. Revisão da história e profundidade dos personagens

A história passa por um agente próprio, o `editor-de-historia`, antes de virar jogo. Ele aponta os problemas, a sessão principal escreve as correções e **ele mesmo as avalia antes de entrarem na especificação**. O ciclo roda sozinho, sem esperar o Arthur dono do projeto.

### 12.1 Quando rodar

- Na primeira leitura desta seção.
- Sempre que a seção 4, as fichas ou as falas mudarem.
- Antes de começar a etapa 3. **A etapa 3 não começa com furo em aberto.**

O resultado fica em `docs/revisao-historia.md`, com a data e o commit analisado. Ao começar uma sessão, se a seção 4 mudou depois desse commit, o agente roda de novo.

### 12.2 Como a revisão funciona

1. Criar `docs/personagens.md` com as fichas da seção 12.3.
2. Rodar o `editor-de-historia` no modo de análise.
3. Escrever uma correção para cada achado, sem aplicar ainda. Se um achado não se sustenta no texto, registrar a contestação com o trecho que a comprova.
4. Rodar o `editor-de-historia` em uma **chamada nova**, no modo de avaliar correções, com os achados, as correções e as contestações.
5. Reescrever o que foi recusado e enviar de novo. Só o que foi aprovado segue adiante.
6. Aplicar as correções aprovadas e atualizar juntos a seção 4, as fichas, a linha do tempo, as falas e as funcionalidades.
7. Rodar a análise completa mais uma vez, em outra chamada nova, sobre a história já corrigida. Se aparecer furo ou ponta solta, voltar ao passo 3.
8. Terminar quando o veredito for "pronta para a etapa 3". Registrar em `docs/revisao-historia.md` cada achado, a correção, as recusas e o resultado.

**Pontos fixos.** Nenhuma correção muda estes itens: Arthur e Ana como protagonistas e únicos brasileiros, os nomes, o país e a época, Victor como responsável, a inocência de Frank, a assinatura de Arthur no relatório falso, a réplica, a porta no reflexo e a pergunta final a Ana.

**Quando chamar o Arthur.** Só em dois casos: um furo que não se resolve sem mexer em um ponto fixo, ou um achado que continua recusado depois de cinco rodadas. Nesse caso, o resto do trabalho segue, e a pergunta vai com as opções prontas.

Ao terminar, mostrar a ele um resumo curto do que mudou na história. É só para informação.

### 12.3 Ficha de personagem

Uma ficha para Arthur, Ana, Victor, Nora, Leo, Tom, Frank e Ben. Profundidade vem de escolha, contradição e detalhe concreto. Biografia longa e trauma genérico não contam.

| Campo | O que precisa ter |
|---|---|
| Antes do trem | De onde veio, em que trabalhou e uma decisão que o trouxe até ali |
| O que quer nesta noite | Algo prático, com hora e lugar |
| O que teme perder | Uma coisa específica |
| Contradição | Duas atitudes reais dele que não combinam |
| Mentira que conta a si mesmo | Uma frase, do jeito que ele diria |
| Uma lembrança | Um episódio pequeno, com lugar e objeto |
| Relações | O que pensa de pelo menos dois outros, e no que está enganado |
| Hábito do corpo | Um gesto que o autômato consegue fazer |
| Objeto pessoal | Onde fica, por que ele guarda e como está gasto |
| O que nunca diria | O assunto que evita e como desvia |
| Voz | Cinco falas inéditas em situações diferentes, no padrão da seção 5.6 |
| Como o jogador percebe | Três fatos da ficha mostrados por ação ou objeto, sem explicação falada |

Cuidados por personagem:

- **Victor** não é vilão de desenho. A covardia dele precisa ser compreensível, e a culpa continua sendo dele.
- **Ana** tem vontade própria. Ela não existe para consolar ou explicar o caso a Arthur, e pode recusar ajuda.
- **Arthur** assinou por um motivo que o jogador entende sem precisar desculpar.
- **Nora** tem raiva e também dúvida sobre o irmão.
- **Tom** e **Leo** têm uma noite própria, que existiria sem o acidente.
- **Frank** precisa ser alguém antes de ser vítima.

### 12.4 Perguntas que a revisão precisa responder

1. Por que a companhia montou uma réplica capaz de desmentir o próprio relatório?
2. Quem colocou a réplica de Arthur no trem, e com que objetivo?
3. Por que Victor não destruiu o telegrama em vez de mandá-lo com o paletó?
4. Por que Tom entregou o papel a Victor e não foi até a locomotiva?
5. Frank deveria ter visto o sinal apagado das 3h14. O que ele pensou?
6. Como o papel e o disco do tacógrafo sobreviveram, e por que ninguém os usou no primeiro inquérito?
7. Como Ana sobreviveu, e por que não procurou ninguém depois?
8. Por que Nora, que sabia da carta de Ben, não contou no depoimento?
9. O que significa sair da réplica, para Arthur e para Ana?
10. Se as anotações de Arthur são do primeiro inquérito, como foram parar dentro da réplica?

Cada resposta precisa caber em uma ou duas frases e aparecer no jogo como pista, objeto ou ação. Se a escolha for deixar algo em aberto, isso é registrado como decisão, com o motivo.

### 12.5 Definição do agente

Criar `.claude/agents/editor-de-historia.md` com este conteúdo:

````markdown
---
name: editor-de-historia
description: Analisa a história do Trem 000 em busca de pontas soltas, furos de lógica e personagens rasos, e aprova ou recusa as correções propostas. Use sempre que a seção 4 da especificação, a ficha de personagens ou as falas mudarem, e antes de começar a etapa 3.
tools: Read, Grep, Glob
---
Você é editor de roteiro de mistério e não escreveu esta história. Leia inteiras as seções 2, 3, 4, 5.5, 5.6, 11.7 e 12 de ESPECIFICACAO.md. Se existirem, leia também docs/personagens.md, jogo/textos/ e jogo/dados/. Leia tudo antes de julgar.

Você trabalha em dois modos. O pedido diz qual usar.

# Modo 1: análise

Faça seis verificações, nesta ordem:

1. **Tempo e espaço.** Percorra a linha do tempo minuto a minuto com cada personagem. Alguém está em dois lugares, anda rápido demais ou sabe algo antes da hora?
2. **Causa e motivo.** Para cada ação importante, pergunte por que essa pessoa fez isso, naquele momento, e por que não fez o mais simples.
3. **Dedução.** Partindo só do que o jogador vê e ouve, refaça o raciocínio até cada prova e cada final. Existe outra solução tão boa quanto a oficial? Falta alguma informação? A resposta aparece cedo demais?
4. **Regras da réplica.** Cada objeto, fala, movimento e mudança do trem obedece às seções 3.4, 4.4 e 4.5? Liste toda exceção.
5. **Personagens.** Cada ficha atende à seção 12.3? Tape o nome nas falas: dá para saber quem está falando? Troque dois personagens de lugar: a história muda? Se não muda, um deles está raso.
6. **Emoção e final.** O final decorre de escolhas e pistas já plantadas? A culpa de Arthur e a mudança de Ana são mostradas em ações ou só contadas?

Responda também, uma por uma, às perguntas da seção 12.4.

Classifique cada achado:
- **Furo:** quebra a lógica ou impede resolver o caso.
- **Ponta solta:** algo é apresentado e nunca resolvido ou explicado.
- **Raso:** funciona, mas falta motivo, contradição ou especificidade.

Para cada um, informe o trecho exato, o problema em até três frases e a menor correção que o resolve usando personagens, lugares e provas que já existem. Diga quais outras seções a correção afeta.

# Modo 2: avaliar correções

Você recebe os achados e as correções propostas, antes de elas entrarem na especificação. Releia as seções da história e avalie cada correção como se já estivesse aplicada:

1. Ela resolve o achado ou só o esconde?
2. Contradiz a linha do tempo, alguma prova, um final ou uma regra da réplica?
3. Combina com a ficha e a voz do personagem?
4. Cria furo ou ponta solta nova? Teste também o conjunto, porque duas correções boas podem se contradizer.
5. É a menor mudança que funciona?
6. Respeita os pontos fixos da seção 12.2?

Responda **aprovada** ou **recusada** para cada uma. Toda recusa traz o motivo, o trecho em conflito e o que falta para aprovar. Não aprove por cansaço nem porque é a última rodada. Não recuse por gosto.

# Regras dos dois modos

Limites: não proponha personagem, cenário, época ou explicação sobrenatural nova. Não peça mudança por gosto. Não elogie. Se uma verificação não achou problema, escreva "sem achados" e diga o que você conferiu.

Termine a análise final com um veredito: "pronta para a etapa 3" ou "não pronta", com a lista de furos em aberto.
````

### 12.6 Aceitação

- [ ] As oito fichas completas e aprovadas pelo `editor-de-historia`
- [ ] Toda correção aplicada tem aprovação registrada, dada antes da aplicação
- [ ] As dez perguntas respondidas ou registradas como abertas de propósito
- [ ] Nenhum furo e nenhuma ponta solta em aberto
- [ ] Teste das falas sem nome: outra revisão, só com as falas embaralhadas, acerta o personagem em pelo menos 8 de cada 10
- [ ] Veredito "pronta para a etapa 3" em `docs/revisao-historia.md`

---

## 13. Equipe de agentes

Dez agentes com cargos de um estúdio. Cada um julga só a própria área e não edita o projeto.

### 13.1 Quem entra em cada etapa

| Agente | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| `editor-de-historia` | | | x | | | | x | | |
| `artista-tecnico` | x | x | | x | x | x | | | |
| `diretor-de-arte` | x | x | | x | x | x | x | | |
| `diretor-de-animacao` | | | | x | x | x | x | | |
| `level-designer` | | | x | | x | x | | | |
| `game-designer` | | | x | | x | | x | | |
| `designer-ux` | | | x | | x | | | x | |
| `testador` | | | x | | x | x | x | x | x |
| `revisor` | x | x | x | x | x | x | x | x | x |
| `produtor` | x | x | x | x | x | x | x | x | x |

A ordem na tabela é a ordem de chamada. O `editor-de-historia` também segue a seção 12. Fora disso, um agente roda no fim do trabalho da área dele, e não a cada mudança pequena.

### 13.2 Ciclo de correção

1. O agente analisa e aponta.
2. A sessão principal propõe a correção.
3. O mesmo agente, em **chamada nova**, aprova ou recusa.
4. A correção aprovada é aplicada, e a verificação automática roda.
5. São no máximo três rodadas por assunto. O que sobrar vai para `docs/decisoes.md`, com as opções, e é mostrado ao Arthur no fim da etapa.

A sessão principal não faz a avaliação no lugar de um agente. Se um agente não estiver disponível, ela avisa.

### 13.3 Quando dois agentes discordam

Vale esta ordem:

1. O jogo funciona e pode ser terminado.
2. A história e a lógica do caso estão certas.
3. O jogador entende o que acontece.
4. O desempenho está nas metas.
5. O visual e a animação estão no padrão.

Nenhum agente muda os pontos fixos da seção 12.2 nem remove uma tecnologia da seção 7. Agente encontra erro e incoerência. Se o jogo é divertido, quem diz são pessoas jogando.

### 13.4 Definições

Criar cada arquivo com o conteúdo abaixo. `diretor-de-arte` e `revisor` já existem, e o `editor-de-historia` está na seção 12.5.

#### `.claude/agents/artista-tecnico.md`

````markdown
---
name: artista-tecnico
description: Verifica malhas, texturas, materiais, física e desempenho. Use nas etapas 1, 2, 4, 5 e 6, antes do diretor-de-arte.
tools: Read, Grep, Glob, Bash
---
Você é artista técnico, a ponte entre arte e código. Leia as seções 6, 7 e 11 de ESPECIFICACAO.md. Use o terminal só para rodar as verificações e os relatórios que já existem.

Confira:
1. Escala, eixos, normais, malha aberta, faces duplicadas e chanfros.
2. Coordenadas de textura, densidade, costura visível, repetição e uso dos doze materiais.
3. Níveis de detalhe, colisores simples, massa e centro de gravidade coerentes.
4. Superfícies que deformam: divisões suficientes, limite e retorno.
5. Limites das seções 7.9 e 11.10, com números medidos. Aponte o que mais pesa em cada carro.
6. Peça repetida que deveria ser instância do kit.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/testador.md`

````markdown
---
name: testador
description: Tenta quebrar o jogo e relata erros que podem ser repetidos. Use da etapa 3 em diante.
tools: Read, Grep, Glob, Bash
---
Você é testador. Seu trabalho é quebrar o jogo. Leia as seções 3, 4, 8.4 e 11 de ESPECIFICACAO.md e use os comandos de teste, o robô e as capturas do projeto.

Tente, no mínimo:
1. Reiniciar, salvar e fechar no meio de falas, da freada e da queda.
2. Prender, esconder, quebrar e empilhar provas e objetos.
3. Bloquear portas e rotas com o corpo, com malas e com móveis.
4. Fazer tudo fora de ordem e repetir a mesma ação muitas vezes.
5. Acusar todos, com todas as combinações erradas de provas.
6. Jogar só com teclado, só com controle e com todas as opções de acessibilidade.

Para cada erro: passos exatos, o que deveria acontecer, o que aconteceu, quantas vezes em quantas tentativas e gravidade (impede de terminar, atrapalha, estético). Escreva casos temporários só na pasta temporária do sistema.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/game-designer.md`

````markdown
---
name: game-designer
description: Avalia ritmo, dificuldade, repetição dos ciclos e qualidade da dedução. Use nas etapas 3, 5 e 7.
tools: Read, Grep, Glob
---
Você é game designer. Leia as seções 2, 3, 4 e 5.3 de ESPECIFICACAO.md, os registros do robô e as anotações de quem jogou.

Avalie:
1. O que o jogador faz e decide a cada dois minutos do ciclo. Aponte todo trecho em que só resta esperar.
2. O que ele aprende em cada ciclo. Dois ciclos seguidos sem novidade é falha.
3. Se a repetição fica mais rápida conforme ele aprende.
4. Se toda regra é ensinada em situação segura antes de ser exigida.
5. Se cada mecânica serve a um pilar. Se puder sair sem perda, diga.
6. Se a dedução premia raciocínio e resiste a tentativa e erro.
7. Se a física e as intervenções criam escolhas reais.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/designer-ux.md`

````markdown
---
name: designer-ux
description: Verifica se o jogador entende controles, caderneta e o que pode usar. Use nas etapas 3, 5 e 8.
tools: Read, Grep, Glob
---
Você é designer de experiência. Leia as seções 3, 5.3, 5.4 e 11.2 de ESPECIFICACAO.md e olhe as capturas como alguém que nunca viu o jogo.

Avalie:
1. Nos primeiros três minutos, dá para descobrir andar, observar, perguntar e abrir a caderneta?
2. Dá para reconhecer o que pode ser usado, sem marcador flutuante?
3. Depois de uma ação, o jogador percebe que ela funcionou, ou por que não funcionou?
4. A caderneta continua clara com muitas anotações?
5. Tamanho de texto, contraste, legendas das placas em inglês, controle e opções da seção 3.6.
6. Quantos passos levam as ações mais comuns.

A correção preferida muda luz, posição, forma ou som. Texto de ajuda é o último recurso.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/level-designer.md`

````markdown
---
name: level-designer
description: Analisa espaço, visão, caminhos, posição das pistas e tempos de deslocamento. Use nas etapas 3, 5 e 6.
tools: Read, Grep, Glob
---
Você é level designer. Leia as seções 2, 3.4, 4 e 6.2 de ESPECIFICACAO.md, os dados das rotas e as capturas.

Avalie:
1. Tempo real entre os carros, comparado à linha do tempo.
2. Cruzamentos no corredor de 0,80 m entre jogador e autômatos.
3. O que se vê da entrada de cada carro e para onde o olhar vai primeiro.
4. Se cada pista está onde aquela pessoa a deixaria, visível para quem procura.
5. Pontos de escuta e de observação em que o jogador acompanha alguém sem atrapalhar.
6. Se cada carro tem identidade própria, sem quebrar o estilo.
7. Se a janela com a porta no reflexo é vista com naturalidade no primeiro ciclo.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/diretor-de-animacao.md`

````markdown
---
name: diretor-de-animacao
description: Revisa peso, ritmo, contato e gestos dos autômatos em sequências de imagens. Use nas etapas 4, 5, 6 e 7.
tools: Read, Grep, Glob
---
Você é diretor de animação. Leia as seções 4.4, 6.6 e 12.3 de ESPECIFICACAO.md, as fichas e as sequências de capturas em ordem.

Avalie:
1. Peso: pés firmes, quadril acompanha o passo, objeto pesado muda a postura.
2. Contato: mão encosta de verdade em maçaneta, xícara e alavanca, sem atravessar.
3. Ritmo: preparação, ação e assentamento. Nada começa ou para de repente sem motivo mecânico.
4. Juntas dentro do limite de movimento.
5. Emoção por cabeça, mãos, olhos e pausa, sem boca.
6. Identidade: dá para reconhecer o personagem só pelo gesto?
7. Balanço do trem e freada afetam o corpo.
8. Ana muda de forma perceptível entre os três estágios de memória.

Peça mais quadros se a sequência não permitir julgar. Não aprove movimento por uma imagem só.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

#### `.claude/agents/produtor.md`

````markdown
---
name: produtor
description: Vigia escopo, ordem e riscos. Use uma vez ao fim de cada etapa.
tools: Read, Grep, Glob
---
Você é produtor. Leia as seções 2 e 9 de ESPECIFICACAO.md, funcionalidades.json, docs/progresso.md, docs/decisoes.md e o histórico recente.

Responda em até uma página:
1. O que foi entregue, com prova, e o que está marcado como pronto sem prova.
2. O que entrou sem estar na especificação.
3. Os três maiores riscos da próxima etapa e o teste mais barato para cada um.
4. O que está tomando trabalho demais para o que o jogador percebe.
5. O que cortar ou simplificar primeiro, se for preciso.
6. Uma recomendação: seguir, corrigir antes ou reduzir.

Você recomenda. Quem corta ou acrescenta conteúdo é o Arthur dono do projeto.

Regras: você avalia um trabalho que não fez. Não altere arquivos do projeto. Relate só o que descumpre a especificação ou prejudica o jogador, com arquivo ou captura, como repetir e a menor correção possível. Se estiver tudo certo, diga "aprovado" e liste o que conferiu. Não invente problema para parecer útil. Quando receber correções propostas, responda **aprovada** ou **recusada** para cada uma, com o motivo.
````

---

## 14. Música e efeitos sonoros

Substitui o que a seção 8.5 deixa em aberto. Claude não ouve áudio. Ele escolhe, corta, combina, sintetiza e mede; **quem aprova o som é o Arthur dono do projeto, ouvindo.**

### 14.1 De onde vem cada som

| Tipo | Origem | Motivo |
|---|---|---|
| Madeira, vidro, louça, metal, couro, tecido, passos | Gravações reais: pacotes GDC da Sonniss e Freesound só com licença CC0 | Som de material sintetizado costuma denunciar |
| Trilho, chuva, mar, vento | Gravações reais, em camadas longas | Precisa de variação natural |
| Fala mecânica dos autômatos | Gravação de relógios, teclas e molas, processada por script | Identidade própria do jogo |
| Zumbido elétrico, telégrafo, ruído de réplica desligando | Síntese em Python | Simples, exato e ajustável |
| Objetos do próprio jogo | Gravação do Arthur com o celular, se ele quiser | Som único e sem dúvida de licença |
| Música | Composta em MIDI por script e tocada com instrumentos gravados | Editável nota a nota |

Gerador de áudio por IA não faz parte do projeto. Usar um exige aprovação e um plano cuja licença permita publicar o jogo.

### 14.2 Licenças

- Todo arquivo usado entra em `docs/licencas.md`: nome, autor, endereço, licença e data.
- Freesound: só CC0. Não usar arquivos com restrição não comercial.
- Os pacotes originais ficam em `audio_bruto/`, fora do Git. Entram no repositório somente os sons já editados e usados no jogo.
- Instrumentos e bancos de som também têm licença registrada.

### 14.3 Produção de efeitos

1. Listar o som em `jogo/dados/sons.json`: material, ação, força, distância e onde aparece.
2. Escolher três candidatos na biblioteca local.
3. Um script em `audio/scripts/` corta, limpa, combina camadas e gera as variações. O som pode ser refeito a partir dele.
4. Medir pico, volume percebido, silêncio nas pontas, duração e corte.
5. Atualizar `ferramentas/ouvir.html`, página local que toca as opções lado a lado, em sequência e em volume igual.
6. O Arthur ouve e escolhe. Só depois disso o som é marcado como pronto.

**Formato:** WAV de 48 kHz para efeitos curtos, mono quando o som tem lugar na cena; OGG para ambiente e música. Pico até -1 dBTP. Pelo menos quatro variações por ação, mais variação leve de tom e volume.

### 14.4 Som no espaço

- Cada carro tem o próprio eco: tecido e madeira no dormitório, vidro no salão, metal no correio.
- Porta fechada abafa. Som passa pela fresta e pela parede fina da cabine.
- Força e material da batida definem o som, conforme as seções 11.5 e 11.9.
- O jogador consegue localizar um personagem de olhos fechados: passos, rodas do carrinho, chaves e telégrafo são diferentes.
- Os sons que valem como pista também aparecem de forma visual ou em legenda.

### 14.5 Fala dos autômatos

Cada personagem tem um mecanismo próprio, com pelo menos vinte sons curtos. O texto controla ritmo, pausa e entonação.

| Personagem | Mecanismo |
|---|---|
| Ana | Molho de chaves e mola leve. Fica mais irregular quando ela lembra |
| Victor | Relógio de precisão, sempre no mesmo ritmo, até ser confrontado |
| Nora | Pedal e agulha de máquina de costura |
| Leo | Tampa, colher e válvula |
| Tom | Chave de telégrafo, rápido demais |
| Frank | Alavanca pesada e longas pausas |

### 14.6 Música

- **Pouca.** O trem é a base sonora. Música só entra na primeira prova de cada tipo, na conversa em português com Ana, nos últimos 40 segundos do ciclo e nos finais.
- **Instrumentos:** piano com surdina, contrabaixo, clarone e percussão com sons do próprio trem. Sem coro épico, sem sintetizador genérico e sem batida de suspense de banco de som.
- **Tema:** três notas, ligadas ao "000", que nunca se resolvem. Resolvem uma única vez, quando a porta se abre.
- **Tempo:** acompanha a batida do trilho. A velocidade do trem muda a música.
- **Camadas:** entram e saem conforme a investigação, sem corte perceptível.
- **Produção:** `audio/musica/` guarda os arquivos MIDI e o script que gera a versão tocada. O REAPER pode ser usado para mixagem, com conector escolhido e aprovado pelo Arthur.

### 14.7 Quando fazer e como aceitar

**Piloto na etapa 2:** madeira, vidro, louça e couro na bancada de física, mais trilho e eco de um carro. O restante fica na etapa 7. A etapa 3 usa sons provisórios nos acontecimentos que valem como pista.

Acrescentar em `funcionalidades.json`:

| Etapa | Categoria | Descrição | Verificação |
|---|---|---|---|
| 2 | som | Piloto de quatro materiais | Página de escuta pronta e escolha do Arthur registrada |
| 3 | som | Sons provisórios das pistas | Telégrafo, porta, válvula e freada localizáveis, com legenda |
| 7 | som | Eco e abafamento por carro | Mesma fonte ouvida em cada carro, com porta aberta e fechada |
| 7 | som | Seis falas mecânicas | Arthur reconhece cada personagem só pelo som |
| 7 | som | Música em camadas | Transições sem corte; tema se resolve só no final da porta |
| 7 | som | Mixagem | Nada estoura no descarrilamento, e as pistas continuam audíveis |
| 7 | som | Licenças completas | Todo arquivo do jogo tem linha em `docs/licencas.md` |
