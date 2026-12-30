# Progresso

**Etapa atual:** 1, modelos-padrão. Só falta a F09. A etapa 2 não começou.

**Pronto:**
- Medidas, paleta e doze materiais (F06 e F07).
- Doze peças aprovadas pelo Arthur e congeladas em `arte/aprovados/`: maçaneta, porta interna, luminária, parafuso, rebite, poltrona, janela, módulos de parede e teto, xícara, pires e placa. Isso fecha a F08.
- Especificação nova no projeto, com os nomes novos em todos os arquivos. `funcionalidades.json` ganhou as F53 a F69.
- Oito agentes novos em `.claude/agents/`, copiados das seções 12.5 e 13.4. Nenhum rodou ainda.
- Regras de antisserrilhado, agentes e som no `CLAUDE.md`.
- Couro com grão fino. Esmalte, ferro pintado e laminado separados pelo brilho e pela superfície: veja `tres_cremes.png`.
- Xícara e placa com o nome Gray Coast Railway; a placa está em inglês.
- Quadros em ordem em `porta_abrindo/` e `xicara_quebrando/`, gravados por `jogo/ferramentas/sequencia.gd`.
- Xícara e pires com física, som de contato e cacos. O teste da louça roda na verificação: parada no pires ela não anda, de 2 cm não quebra e de 1 m quebra.
- `jogo/cenas/prova_encaixe.tscn` monta um trecho de carro para conferir as junções. A luz é provisória.
- `ferramentas/aprovar.py` e a proteção pelo manifesto. Testado em uma cópia antes de haver aprovados reais: acusa o aprovado alterado e volta a passar quando ele é restaurado.

**Falta na etapa 1:**
- F09: ver a verificação falhar com um aprovado alterado. A regra que protege `aprovados/` barra o Claude até em uma cópia do projeto; o Arthur faz o teste ou autoriza outro jeito.
- `artista-tecnico`, `revisor` e `produtor` no fechamento da etapa, pela tabela da seção 13.1.

**Revisão da história, pendente:** a seção 12.1 manda rodar o `editor-de-historia` já na primeira leitura. Não rodou, porque o Arthur pediu para parar depois do commit. Faltam `docs/personagens.md` e `docs/revisao-historia.md`. É obrigatória antes da etapa 3.

**Para a etapa 2, pedido pelo Arthur:**
- Bancada da louça: xícara e pires quebrados ficaram para lá. Corrigir a faixa verde na fratura, acrescentar o pó branco e impedir que a xícara suba ao bater.
- Cena de encaixe: luz menos uniforme, com áreas de sombra; rodapé e batente encostando sem fresta; variação entre os painéis. Janela, módulos e porta estão congelados: o que exigir mudar o modelo precisa de nova aprovação.
- Antisserrilhado da seção 7.10 (F60): comparar MSAA 4x com SMAA, MSAA 8x e TAA na sala de prova.
- Piloto de som (F63): criar `ferramentas/ouvir.html`. Os sons da louça de hoje são sintetizados e não passaram pela escolha do Arthur, então não estão prontos. A seção 14.1 pede gravação real para louça.

**Falta decidir (Arthur):**
- `audio_bruto/sons.txt` lista sons CC BY e CC BY-NC. A seção 14.2 só aceita CC0 do Freesound e proíbe a restrição não comercial. Decidir antes do piloto de som.
- F67, "Música em camadas", vem da seção 14.7 e pede o tema próprio da 14.6. A decisão que vale é usar músicas existentes na versão pessoal. Resolver na etapa 7 como a F67 será conferida.
- `jogo/textos/amostras.json` ainda não tem as três amostras novas da seção 5.6: Frank antes do tacógrafo, Ana mais tarde e Arthur.

**Próximo passo, no PC de casa (RTX 4060 Ti):** a `etapa-1` ainda não foi enviada ao GitHub, e `audio_bruto/` fica fora do Git: leve os dois. Depois, conferir `docs/ambiente.md` nessa máquina, fechar a F09 e rodar os agentes de fim de etapa. A etapa 2 só começa quando o Arthur pedir. O desempenho é medido só nesse PC.

**Bom saber:**
- `folha.py` grava duas folhas por vez. Cinco Godots juntas esgotaram a memória da placa de vídeo.
- A luminária tem duas luzes no nó `Luz`: uma ilumina o refletor, a outra a parede e o carro. Para apagar, esconda `Luz` e zere `energia` na lâmpada e no vidro.
- Os pesos do vértice são: vermelho = desgaste, verde = abertura, azul = emissão, alfa = segunda cor (0 pinta letra e friso).
- Vidro não enxerga outro vidro atrás dele. Por isso a lâmpada é leitosa e opaca.
- A física usa o motor Jolt. Com o motor padrão da Godot, a xícara afundava 5 mm no pires.
- A simplificação automática de malha (LOD) está desligada na importação, porque apagava o friso da louça. Se o desempenho da etapa 2 pedir, religue peça por peça e confira as folhas.
- Placa, janela, porta e cacos da xícara estão perto do limite de 8.000 triângulos. A poltrona tem limite próprio de 15.000 e usa quase tudo.
- `noise_vector`, do Blender, muda com o relógio. Fixe a semente com `noise.seed_set`.
- O verniz reflete o que estiver em volta. Sem `ReflectionProbe` no interior, com `blend_distance` 0, o jacarandá fica cinza. O carro da etapa 2 precisa disso.

**Melhoria que o `diretor-de-arte` apontou e ficou para depois:** as letras menores da placa viram ruído a mais de 3 m.
