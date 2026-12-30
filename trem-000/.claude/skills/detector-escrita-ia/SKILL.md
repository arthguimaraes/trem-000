---
name: detector-escrita-ia
description: "Detecta sinais de escrita por IA (catálogo da Wikipédia) em textos PT/EN e reescreve os trechos. Use quando pedirem para checar se um texto parece IA/ChatGPT ou para \"humanizá-lo\"."
---

# Detector e revisor de escrita por IA

Esta skill transforma o catálogo comunitário "Wikipedia:Signs of AI writing" em um processo de revisão. O objetivo é duplo: **mostrar onde um texto tem cara de IA e por quê**, e **ajudar a reescrever** esses trechos com escrita mais direta e específica.

O catálogo completo, com palavras-chave em inglês e equivalentes em português, está no **Apêndice** no fim deste arquivo. Consulte-o em toda análise — os números de seção citados abaixo (1.1, 2.3 etc.) se referem a ele.

## Por que ter cuidado

A própria página da Wikipédia insiste nisto, e vale repetir ao usuário quando fizer sentido:
- Nenhum padrão sozinho prova autoria. Os modelos aprenderam com texto humano, e muita gente escreve assim.
- Pessoas comuns acertam pouco acima do acaso; detectores automáticos têm taxa de erro relevante.
- Acusar alguém injustamente tem custo real (um aluno, um colega, um editor novato).

Por isso o resultado é sempre um **grau de suspeita com evidências**, nunca "foi IA" ou "foi humano" com certeza — a não ser que haja sinal inequívoco (vazamento do chat, `oaicite`, marcador não preenchido, `utm_source=chatgpt.com`), e mesmo assim diga exatamente o que o sinal prova.

## Processo

### 1. Entender o pedido
Identifique o que o usuário quer:
- **Detectar e revisar** (padrão): relatório + reescrita.
- **Só detectar**: relatório sem reescrita.
- **Só reescrever/humanizar**: pule o relatório detalhado, mas liste brevemente o que mudou.

Observe também o **tipo de texto** e a **data**, se souber. Texto anterior a 30/11/2022 quase certamente é humano. O tipo muda o peso dos sinais: Markdown num e-mail ou num verbete é suspeito; num README é normal. Regra de três numa nota de commit é estranha; num discurso, é retórica comum.

### 2. Triagem automática (se o script estiver disponível)
Se a pasta da skill tiver `scripts/triagem.py`, rode o script nos trechos superficiais (palavras, expressões, marcação):

```bash
python scripts/triagem.py texto.txt
# ou: echo "texto" | python scripts/triagem.py -
```

Ele mostra densidade de vocabulário de IA, padrões encontrados por força (inequívoco → fraco) e exemplos de contexto. Se o script não existir, faça essa varredura você mesmo com as listas de palavras do catálogo. Trate o resultado como lista de candidatos: confira cada um no contexto e descarte falsos positivos (ex.: "fundamental" num texto de física, "associado a" num texto de química, "em vez de" numa instrução comum).

### 3. Leitura atenta
O script não pega o que mais importa. Leia o texto procurando os padrões de **conteúdo** do catálogo, que exigem julgamento:
- afirmações de importância/legado sem fato concreto por trás (1.1);
- ênfase em *quem* cobriu o assunto em vez de *o que* disseram (1.2);
- frases que terminam com gerúndio interpretativo (1.3);
- "está associado a" no lugar do fato direto (1.4);
- "especialistas afirmam" sem nome (1.5);
- estrutura "apesar de… enfrenta desafios… perspectivas futuras" (1.6);
- regra de três repetida, paralelismos negativos, verbos de ligação evitados (seção 2);
- ressalvas sobre fontes e "enquadramentos corretivos" (4.2);
- formatação de chat no lugar errado (seções 3 e 5);
- em notas de alteração/commits: garantias de conformidade e menção ao que foi "preservado" (seção 8).

Considere também os **sinais de escrita humana** (seção 10) e lembre-se dos **indicadores que não funcionam** (seção 11) — não use gramática perfeita, formalidade ou falta de fontes como evidência.

### 4. Avaliar o conjunto
Pese os sinais juntos. Um texto com vários sinais fortes de categorias diferentes é bem mais suspeito do que um com muitos sinais fracos da mesma categoria. Use esta escala:

| Grau | Quando usar |
|---|---|
| **Muito provável** | Há sinal inequívoco, ou vários sinais fortes de categorias diferentes |
| **Provável** | Alguns sinais fortes + vários médios, bem distribuídos |
| **Inconclusivo** | Sinais médios/fracos isolados, ou que têm explicação plausível no gênero do texto |
| **Pouco provável** | Quase nenhum sinal e presença de marcas humanas (detalhes específicos, frases simples, opiniões categóricas, pequenas imperfeições naturais) |

Se o usuário tiver contexto que muda a leitura (data, autor, gênero), use-o e diga como influenciou.

### 5. Reescrever (quando pedido)
Reescreva **só os trechos problemáticos**, preservando sentido, fatos e a voz do autor. Princípios:
- **Troque afirmação de importância por fato.** "Desempenha um papel crucial na economia" → "responde por 12% do PIB do estado" (se o fato estiver no texto ou no contexto). Se não houver fato, prefira cortar a frase a inventar — e avise o usuário do que faltou.
- **Diga a relação direta.** "Está associado à orquestra" → "toca violino na orquestra".
- **Use "é", "tem", "há".** "Serve como sede" → "é a sede".
- **Corte gerúndios interpretativos** do fim das frases.
- **Quebre a regra de três** quando ela for automática: use dois itens, quatro, ou só o que importa.
- **Desfaça paralelismos negativos** que corrigem um equívoco inexistente.
- **Remova ressalvas vazias** ("vale ressaltar que", "com base nas informações disponíveis").
- **Tire formatação de chat** (negrito excessivo, listas com cabeçalho, emojis, títulos em Markdown) quando o destino não for Markdown.
- **Não invente nada.** Se um trecho só existe para encher, a reescrita honesta é mais curta.
- **Respeite o formato de destino.** Redação, e-mail, relatório e verbete são texto corrido: a versão revisada não leva negrito com `**`, títulos com `#`, listas com cabeçalho nem emojis — nem no título. Se precisar destacar o título, escreva-o numa linha sozinha, sem marcação.
- **Não troque um vício por outro**: evite inserir sinônimos rebuscados ou o próprio vocabulário de IA na versão nova. Releia a reescrita com o mesmo olhar crítico.

## Formato da resposta

Responda no idioma do usuário (em português, se ele escreveu em português). Use esta estrutura, adaptando o tamanho ao texto — um parágrafo curto não precisa de relatório longo:

```
## Veredito
[Grau de suspeita] — uma ou duas frases explicando o porquê, citando os sinais mais pesados.

## Sinais encontrados
| Trecho | Padrão | Força | Por que chama atenção |
|---|---|---|---|
| "…trecho literal…" | Nome do padrão (seção do catálogo) | Forte/Médio/Fraco | explicação curta |

## Sinais de escrita humana  (só se houver)
- …

## Versão revisada  (se pedida)
[texto reescrito]

## O que mudou
- lista curta das mudanças principais e de qualquer informação que faltou e precisa ser preenchida pelo autor
```

Se o texto for longo, agrupe os sinais por categoria em vez de listar cada ocorrência, e mostre 1–2 exemplos de cada.

## Revisando o próprio texto
Quando for usar a skill para revisar algo que o Claude escreveu, pule o veredito e vá direto à leitura atenta + reescrita silenciosa. O alvo é o mesmo: menos afirmações de importância, mais fatos; frases simples; nada de formatação ou ressalvas que não servem ao leitor.

---

## Apêndice — Catálogo de padrões de escrita por IA

Baseado em "Wikipedia:Signs of AI writing" (versão de novembro de 2026), mantida pelo WikiProject AI Cleanup. A página original foi escrita para detectar texto gerado por IA *na Wikipédia*; alguns sinais valem para qualquer texto, outros só para wikitexto. As equivalências em português são adaptações (a página original trata do inglês) e devem ser tratadas com mais cautela do que as palavras originais.

Cada padrão traz uma **força** indicativa:
- **Forte** — quase nunca aparece em texto humano; sozinho já levanta suspeita séria.
- **Médio** — comum em IA, mas também aparece em humanos; precisa de outros sinais junto.
- **Fraco** — só vale como reforço.

### Sumário
1. Conteúdo
2. Língua e gramática
3. Estilo e formatação
4. Mensagens dirigidas ao usuário (vazamentos do chat)
5. Marcação e erros técnicos
6. Citações e fontes
7. Comentários e discussões
8. Resumos de edição / notas de alteração
9. Diversos (contexto e comportamento)
10. Sinais de escrita humana
11. Indicadores que NÃO funcionam
12. Indicadores históricos (modelos antigos)
13. Vocabulário por época

---

### 1. Conteúdo

O modelo "regride à média": troca fatos específicos e incomuns por descrições genéricas e positivas. O texto fica cheio de afirmações sobre importância e pobre em fatos verificáveis.

#### 1.1 Ênfase indevida em importância, legado e tendências amplas — Médio/Forte
Infla a importância do tema dizendo que detalhes arbitrários "representam" ou "contribuem para" algo maior.
- EN: *stands/serves as, is a testament/reminder, a crucial/pivotal/vital/key role/moment, underscores/highlights its importance, reflects broader, symbolizing its enduring/lasting, setting the stage for, marking/shaping the, represents a shift, key turning point, evolving landscape, focal point, indelible mark, deeply rooted, forms part of the wider*
- PT: *desempenha um papel crucial/fundamental, é um testemunho de, marca um ponto de virada, reflete tendências mais amplas, deixou uma marca indelével, profundamente enraizado, abre caminho para, simboliza seu legado duradouro, no cenário em constante evolução*
- Variante: **"isso moldou discussões/debates sobre X, Y e Z"** (frequentemente com regra de três).

#### 1.2 Ênfase indevida em notoriedade, atribuição e cobertura da mídia — Médio
Tenta provar que o assunto é relevante listando *que tipo* de veículo o cobriu, sem dizer *o que* a cobertura diz. Comum de meados de 2025 a meados de 2026.
- EN: *independent coverage, regional/national media outlets, trade publications, cited/featured/profiled in*
- PT: *recebeu cobertura de veículos nacionais e regionais, foi destaque em publicações especializadas*
- **Identificação por fontes primárias/terciárias** (muito comum em 2026): *databases/records list X as…, his professional profile lists…, was identified by [fonte] as…* → PT: *registros identificam X como…, seu perfil profissional lista…*
- **Presença online**: *maintains an active/strong digital/social media presence* → PT: *mantém uma presença ativa nas redes sociais*.

#### 1.3 Análises superficiais — Forte
Comentário vago de significado pendurado no fim da frase com gerúndio, às vezes atribuído a uma fonte que não disse isso.
- EN: *…, highlighting/underscoring/emphasizing…, ensuring…, reflecting/symbolizing…, contributing to…, fostering…, enhancing…, valuable insights, resonate with*
- PT: *…, destacando/ressaltando…, garantindo…, refletindo…, contribuindo para…, fomentando…, promovendo…, oferecendo insights valiosos*

#### 1.4 Expressão vaga de conexão ou associação — Forte (2026)
Em vez de dizer o fato ("foi CEO da empresa"), diz que a pessoa "está associada a" ou "conectada com".
- EN: *in connection with, connected with/to, in association with, associated with, widely associated*
- PT: *está associado a, em conexão com, ligado a, vinculado a*

#### 1.5 Atribuições vagas e generalização de opiniões — Médio
"Especialistas afirmam", "observadores citam" — e exagero na quantidade de fontes (diz "diversos críticos" citando um só).
- EN: *Industry reports, Observers have cited, Experts argue, Some critics argue, several sources*
- PT: *especialistas apontam, analistas destacam, diversas fontes indicam, é amplamente reconhecido*

#### 1.6 Conclusões-roteiro sobre "desafios e perspectivas futuras" — Forte
Seção "Desafios" que começa com "Apesar de seu [elogio], X enfrenta desafios…" e termina com nota otimista ou especulação; às vezes seguida de "Perspectivas futuras". O sinal é a fórmula rígida, não a mera menção a desafios.
- EN: *Despite its…, faces several challenges, Despite these challenges, Future Outlook*
- PT: *Apesar de…, enfrenta diversos desafios; Apesar desses desafios; Perspectivas futuras*

#### 1.7 Seção "Prêmios e reconhecimento" — Médio
Títulos no formato "X e Y", especialmente "Awards and recognition" / "Prêmios e reconhecimento" / "Reconhecimento".

---

### 2. Língua e gramática

#### 2.1 Alta densidade de "vocabulário de IA" — Forte quando muitas palavras aparecem juntas
Uma ou duas são coincidência; muitas, repetidas, é um dos sinais mais fortes. Ver a lista por época na seção 13.
- Lista geral EN: *Additionally (abrindo frase), align with, boasts (= has), bolstered, crucial, deep dive, delve, emphasizing, enduring, enhance, fostering, garner, highlight (verbo), interplay, intricate/intricacies, landscape (abstrato), meticulous, pivotal, robust, showcase, tapestry (abstrato), testament, underscore (verbo), valuable, vibrant*
- Equivalentes PT frequentes: *Além disso (abrindo frase), crucial, fundamental, essencial, robusto, vibrante, rico (abstrato), intrincado, meticuloso, aprofundar/mergulhar em, panorama/cenário (abstrato), tapeçaria (abstrato), ressaltar, sublinhar, destacar, evidenciar, fomentar, potencializar, alavancar, multifacetado, valioso, dinâmico, notável*
- Vale ser literal: o fato de uma palavra ser abusada não significa que seus sinônimos também sejam.

#### 2.2 Evitar verbos de ligação simples ("é"/"são") — Médio
Troca "é" por "serve como", "atua como", "representa", "se configura como"; troca "tem" por "conta com", "possui", "oferece", "ostenta".
- EN: *serves as / stands as / marks / functions as / represents, boasts/features/offers*
- PT: *serve como, atua como, se configura como, se consolida como, conta com, ostenta, oferece*

#### 2.3 Paralelismos negativos — Forte em excesso
Soa como se estivesse corrigindo um equívoco que ninguém teve.
- **Não apenas X, mas também Y**: *not only… but…, it's not just…, it's…* → PT: *não apenas… mas também…, não é só…, é…*
- **Não X, mas Y**: *it's not…, it's…; no…, no…, just…* → PT: *não se trata de…, mas de…; sem…, sem…, apenas…*
- **Y em vez de X** (muito comum em 2026): *…rather than…* → PT: *…em vez de/ao invés de…, mais do que simplesmente…*

#### 2.4 Tratar títulos genéricos como nomes próprios — Médio
Abre o texto definindo o título como se fosse uma entidade: "Igrejas históricas do condado X **refere-se** às igrejas…".

#### 2.5 Regra de três — Médio (Forte em contextos onde ninguém faria floreio, como notas de alteração)
"Adjetivo, adjetivo e adjetivo"; "frase curta, frase curta e frase curta". Usada para fazer análises superficiais parecerem completas.

---

### 3. Estilo e formatação
- Títulos de seção em Title Case (Todas As Iniciais Maiúsculas) em vez de só a primeira. — Médio
- Excesso de **negrito** na prosa, às vezes com asteriscos literais. — Médio
- Listas verticais com "cabeçalho embutido" (**Termo:** explicação). — Médio
- Níveis de título errados (H1 com o próprio título, vários H1). — Médio
- Emojis no início de títulos ou itens de lista. — Forte em contexto formal
- Aspas e apóstrofos curvos (“ ” ’) onde o resto usa retos. — Fraco/Médio

---

### 4. Mensagens dirigidas ao usuário (vazamentos do chat)

#### 4.1 Comunicação colaborativa — Forte/Inequívoco
Texto que era conversa com o usuário e foi colado no produto final, inclusive em comentários ocultos.
- EN: *a Wikipedia-style article, I hope this helps, Of course!, Certainly!, You're absolutely right!, Would you like…, is there anything else, let me know, here is a…, verify… before publishing*
- PT: *Claro!, Com certeza!, Aqui está…, Espero que ajude, Quer que eu…?, Posso ajudar com mais alguma coisa?, Você tem toda razão!, revise antes de publicar*

#### 4.2 Ressalvas sobre fontes e uso recomendado — Forte (é um dos mais comuns em 2026)
- **2023–2024**: avisos didáticos, "é importante notar que…", conselhos de segurança ao leitor.
- **2024–2025**: "informações específicas são limitadas", "não amplamente documentado", "com base nas informações disponíveis", "nas fontes fornecidas"; especula o que a informação "provavelmente" é; "mantém a vida pessoal reservada".
- **Meados de 2026 em diante** (≈ GPT-5.6): "enquadramentos corretivos":
  - "[afirmação] deve ser tratada como [especulativa/simbólica] em vez de [definitiva]";
  - "as informações disponíveis não estabelecem, por si só, [conclusão]";
  - "não deve ser confundido com…" (menos confiável).
  Antes de julho de 2026 esse padrão é raríssimo.
- PT: *vale ressaltar que, é importante notar que, embora detalhes específicos sejam escassos, com base nas informações disponíveis, não está amplamente documentado, deve ser entendido como… e não como…, isso por si só não comprova*

#### 4.3 Modelos de frase e marcadores não preenchidos — Inequívoco
- Lacunas: *[Nome do Artista], (Adicione a URL aqui), [Inserir data]*
- Datas fictícias: *2025-XX-XX*, especialmente em datas de acesso.
- URLs fictícias: *INSERT_SOURCE_URL_##, example.com/source1*

---

### 5. Marcação e erros técnicos
- **Markdown onde não deveria haver** (wikitexto, Word, e-mail em texto puro, formulário): `**negrito**`, `# Título`, `---` como divisor, `[texto](url)`, blocos de código ```` ``` ```` — o mais inequívoco é um bloco marcado como "wikitext". — Forte
- **Estrutura interna do chatbot vazando**: `contentReference[oaicite:1]`, `oai_citation`, `turn0search0`, `:contentReference`, marcadores de citação crus. — Inequívoco
- Categorias inexistentes, predefinições/templates que não existem. — Médio

---

### 6. Citações e fontes
- Vários links externos quebrados que nunca existiram (nem no Internet Archive). — Forte
- DOI que não resolve ou ISBN com dígito verificador inválido. — Forte
- DOI válido, mas que leva a um artigo sem relação; autores impossíveis (falecidos na data, volume inexistente). — Forte
- Livros citados sem página nem URL. — Fraco/Médio
- Uso incorreto ou fora do padrão de referências (sintaxe de reuso errada, fonte irrelevante). — Médio
- **`utm_source=chatgpt.com` / `utm_source=openai` / `utm_source=copilot.com` / `referrer=grok.com` em URLs** — prova o uso da ferramenta para achar a fonte, não necessariamente para escrever o texto. — Forte
- Referências nomeadas declaradas, mas não usadas no corpo (ou usadas sem definição). — Médio

---

### 7. Comentários e discussões
Além de qualquer padrão acima, quem cola texto de IA em discussões tende a:
- Citar regras/políticas de forma errada ou inventar atalhos que não existem.
- Inserir avisos/banners sempre que os menciona.
- Escrever comentários longos divididos em seções com títulos.
- Minimizar o uso de IA ("isso reflete minhas próprias ideias", "fiz revisão humana").
- Pedir que os críticos digam exatamente o que melhorar.
- Tratar a suspeita como "especulação sem evidência concreta".
- Pedir que o foco seja o conteúdo, não a origem.
- Tom de atendimento ao cliente: "revisei cuidadosamente", "peço desculpas por qualquer inconveniente que eu possa ter causado", "se houver pontos específicos, por favor indique e tentarei resolver".
- (Discutido na página de discussão, não consolidado: atacar intenções do interlocutor de forma passivo-agressiva; esquecer o assunto da discussão.)

---

### 8. Resumos de edição / notas de alteração (commits, changelogs, "o que mudei")
Fórmulas rígidas; quanto mais o resumo foge do molde, menos provável que seja IA. Abreviações humanas ("ce", "typo") apontam o contrário.
- **Garantia pronta de conformidade**: *ensured… adheres to, refined, enhanced, streamlined, improved clarity and flow, neutral/encyclopedic tone, in compliance with guidelines* → PT: *aprimorei a clareza e a fluidez, garanti a conformidade com as diretrizes, ajustei para um tom neutro e enciclopédico*
- **Menção ao que foi preservado/evitado**: *preserved, retained, avoided, ensured, aimed to* → PT: *preservando o significado original, mantendo a estrutura, evitando alterações em…* (humanos raramente descrevem o que *não* fizeram)
- **Ênfase na presença/confiabilidade das fontes**: *added sourced/verified content, with independent secondary sources, improved attribution*
- **Excesso de nomes de parâmetros e marcação**: lista campos, templates, "inline citations", "internal links".
- **Referência à revisão**: *addressed reviewer feedback by…* (óbvio demais para um humano dizer).
- Resumos antigos: primeira pessoa, emoji, Markdown, "**Resumo conciso:**".

---

### 9. Diversos (contexto e comportamento)
- **Mudança brusca de estilo**: gramática impecável no texto, mas não nas outras mensagens da mesma pessoa; ou estilo que muda junto com a época dos modelos. Estilo constante desde antes de 2022 sugere humano.
- **"Declarações de submissão"** para revisores dentro do próprio rascunho ("Nota ao revisor: este rascunho é neutro e bem referenciado…").
- **Avisos de manutenção pré-colocados** (ex.: rascunho que já vem marcado como "recusado" sem justificativa).
- **Páginas de perfil prontas**: "Bem-vindo à minha página!", "Sobre mim", "Meus interesses", "Vamos nos conectar!", com emojis e negrito.
- **Volume suspeito**: muitas edições benignas e rápidas em temas sem relação (só como reforço, nunca como acusação isolada).
- **Diferenças entre modelos**: ChatGPT e Grok tendem a contextualizar mais; Gemini e Claude, a ser mais concisos. Grok abusa de *causal, empirical, correlate, underscore*.
- **Vieses**: viés ocidental, alucinações maiores em línguas menos faladas.

---

### 10. Sinais de escrita humana
- **Data**: texto anterior a 30/11/2022 (lançamento do ChatGPT) praticamente descarta IA.
- **Capacidade de explicar** as próprias escolhas e erros (ex.: mostrar o trecho real da fonte, explicar o link errado como erro de digitação).
- **Sintaxe humana**, mais comum em texto humano do que em IA:
  - frases simples com "é/tem/há" (*there is, it has*);
  - palavras simples em vez de sinônimos rebuscados (*escreveu* vs. *autorou*; *usou* vs. *utilizou*; *morreu* vs. *faleceu*; *mudou-se* vs. *realocou-se*);
  - superlativos e afirmações categóricas ("o primeiro", "o único", "um dos melhores");
  - qualificadores e intensificadores ("muito", "talvez", "tende a").

---

### 11. Indicadores que NÃO funcionam
Acusações falsas afastam pessoas. Não use estes como evidência:
- Gramática perfeita.
- Mistura de registro casual e formal (pode ser alguém da área técnica, jovem, neurodivergente, ou vários autores).
- Prosa "sem graça" ou "robótica".
- Prosa "chique", acadêmica ou formal (só palavras *específicas* importam, não formalidade em geral).
- Palavras de transição isoladas (*Além disso, Consequentemente*).
- Conteúdo sem fontes (a maioria é anterior aos LLMs; IA moderna até cita).
- Wikitexto/formatação bizarra aleatória (mais típica de bugs de editor visual ou extensões).
- Formatação correta.
- Ferramentas detectoras (GPTZero, Pangram etc.) usadas sozinhas — têm taxa de erro relevante. E pessoas comuns acertam pouco acima do acaso; só leitores muito experientes acertam bem.

---

### 12. Indicadores históricos (modelos antigos; úteis para textos de 2022–2025)
- **Linguagem promocional, de folheto turístico** (2023–2025): *boasts a, vibrant, rich, profound, nestled, in the heart of, groundbreaking, renowned, diverse array, commitment to, natural beauty* → PT: *localizado no coração de, rica herança, deslumbrante, renomado, inovador, compromisso com*
- **Menção à data de corte** (2022–2023): *as of my last knowledge update* → PT: *até minha última atualização*
- **Resumos de seção / conclusão**: *In summary, In conclusion, Overall* → PT: *Em suma, Em resumo, Em conclusão, De modo geral*
- **Recusa do prompt**: *as an AI language model, I'm sorry, but…* → PT: *como modelo de linguagem, não posso…*
- **Excesso de travessões (—)** (2022–set/2026), geralmente com espaços ao redor e em lugares onde humanos usariam vírgula, parênteses ou dois-pontos. Só vale combinado com outros sinais.
- **Cortes abruptos** no fim do texto (limite de tokens).
- **Datas de acesso desatualizadas** em relação à data da edição.
- **Variação elegante**: trocar de sinônimo a cada menção para não repetir palavras (penalidade de repetição).

---

### 13. Vocabulário por época (palavras que aparecem juntas)
- **2023 – meados de 2024 (GPT-4)**: Additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, key, landscape, meticulously, pivotal, underscore, tapestry, testament, valuable, vibrant
- **Meados de 2024 – meados de 2025 (GPT-4o)**: align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant
- **Meados de 2025 – meados de 2026 (GPT-5)**: emphasizing, enhance, highlighting, showcasing + vocabulário de notoriedade/cobertura (1.2)
- **Meados de 2026 em diante (GPT-6)**: challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally — com mais pontos e vírgulas e frases curtas (≈ 8–20 palavras).

Em 2026, os sinais mais comuns em texto novo (fora os inequívocos) são: Markdown, notas de alteração escritas por IA, ressalvas sobre fontes, conexão/associação vaga e ênfase em identificação por fontes primárias.