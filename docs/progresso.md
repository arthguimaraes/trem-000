# Progresso

**Etapa atual:** 1, modelos-padrão. F06 a F09 comprovadas. A etapa 2 não começou.

**Pronto:**
- Medidas, paleta e doze materiais (F06 e F07). Prova da F06, em uma cópia: porta 5 cm mais larga e mais alta e janela 5 cm mais larga em `padroes.py`. A porta, a janela e o vão do módulo de parede acompanharam sozinhos, e as outras peças não mudaram.
- Doze peças aprovadas pelo Arthur e congeladas em `arte/aprovados/`: maçaneta, porta interna, luminária, parafuso, rebite, poltrona, janela, módulos de parede e teto, xícara, pires e placa. Isso fecha a F08.
- Especificação nova no projeto, com os nomes novos em todos os arquivos. `funcionalidades.json` ganhou as F53 a F69.
- Oito agentes novos em `.claude/agents/`, copiados das seções 12.5 e 13.4. No fechamento da etapa 1 rodaram `artista-tecnico`, `revisor` e `produtor`: veja abaixo.
- Regras de antisserrilhado, agentes e som no `CLAUDE.md`.
- F09: em 30/12/2026, `arte/aprovados/placa.glb` foi alterado e restaurado fora da sessão do Claude. A verificação falhou com "placa: arte\aprovados\placa.glb mudou depois de aprovado" e voltou a passar depois da restauração, com a assinatura igual à do manifesto.
- Placa de vídeo trocada: a RX 7600 dá a mesma imagem que a RTX 3060 Ti. Compare em `nvidia_amd_cena.png` e `nvidia_amd_detalhes.png` (NVIDIA, AMD e diferença aumentada oito vezes).
- Desempenho medido nas duas placas: veja `docs/desempenho.md`. Falta a RTX 4060 Ti.
- Couro com grão fino. Esmalte, ferro pintado e laminado separados pelo brilho e pela superfície: veja `tres_cremes.png`.
- Xícara e placa com o nome Gray Coast Railway; a placa está em inglês.
- Quadros em ordem em `porta_abrindo/` e `xicara_quebrando/`, gravados por `jogo/ferramentas/sequencia.gd`.
- Xícara e pires com física, som de contato e cacos. O teste da louça roda na verificação: parada no pires ela não anda, de 2 cm não quebra e de 1 m quebra.
- `jogo/cenas/prova_encaixe.tscn` monta um trecho de carro para conferir as junções. A luz é provisória.
- `ferramentas/aprovar.py` e a proteção pelo manifesto. Testado em uma cópia antes de haver aprovados reais: acusa o aprovado alterado e volta a passar quando ele é restaurado.

**Revisão da história, pendente:** a seção 12.1 manda rodar o `editor-de-historia` já na primeira leitura. Não rodou, porque o Arthur pediu para parar depois do commit. Faltam `docs/personagens.md` e `docs/revisao-historia.md`. É obrigatória antes da etapa 3.

**Para a etapa 2, pedido pelo Arthur:**
- Bancada da louça: xícara e pires quebrados ficaram para lá. Corrigir a faixa verde na fratura, acrescentar o pó branco e impedir que a xícara suba ao bater.
- Cena de encaixe: luz menos uniforme, com áreas de sombra; rodapé e batente encostando sem fresta; variação entre os painéis. Janela, módulos e porta estão congelados: o que exigir mudar o modelo precisa de nova aprovação.
- Antisserrilhado da seção 7.10 (F60): comparar MSAA 4x com SMAA, MSAA 8x e TAA na sala de prova.
- Piloto de som (F63): criar `ferramentas/ouvir.html`. Os sons da louça de hoje são sintetizados e não passaram pela escolha do Arthur, então não estão prontos. A seção 14.1 pede gravação real para louça.

- Achados do `artista-tecnico` para a etapa 2: testar cedo a marca da mão e de objetos pequenos no assento e no braço da poltrona, que têm poucas divisões da frente para trás (corrigir isso muda uma peça aprovada); repartir a massa dos cacos pelo tamanho de cada um; dar colisor à porta, à parede, ao teto e à poltrona.
- `project.godot` ainda não liga o antisserrilhado. As folhas usam MSAA próprio e saem mais limpas que o jogo.

**Fechamento da etapa 1:**
- `artista-tecnico`: aprovado, sem impedimento.
- `revisor`: nenhum defeito nas peças. Pediu a prova da F06 e fotos nas fichas. Uma segunda chamada aprovou as correções, menos a xícara, que só tinha duas fotos, e o registro dos agentes. Os dois foram resolvidos depois dela.
- `produtor`: seguir. As peças não precisam de retrabalho. Riscos da etapa 2, com o teste mais barato: a imagem não chegar ao alvo (mexer só em luz, sombra e reflexo na cena de encaixe e comparar com uma foto, antes de construir), bordas e letras exigirem mudar peça congelada (ligar MSAA 4x com SMAA na mesma câmera, parada e andando) e o couro não ceder bem (marca de mão e de corpo em uma cópia da poltrona).

**Falta decidir (Arthur):**
- O `produtor` sugere dividir a etapa 2 em duas entregas, sem cortar nada: primeiro a imagem (F10 a F18 e F60), depois física e som.
- `audio_bruto/sons.txt` lista sons CC BY e CC BY-NC. A seção 14.2 só aceita CC0 do Freesound e proíbe a restrição não comercial. Decidir antes do piloto de som.
- F67, "Música em camadas", vem da seção 14.7 e pede o tema próprio da 14.6. A decisão que vale é usar músicas existentes na versão pessoal. Resolver na etapa 7 como a F67 será conferida.

**Próximo passo:** a etapa 2, quando o Arthur pedir. O trabalho continua neste PC, com a RX 7600. A lista `audio_bruto/sons.txt` vai para o Git, e os áudios da pasta não.

**Bom saber:**
- `folha.py` grava duas folhas por vez. Cinco Godots juntas esgotaram a memória da placa de vídeo.
- A luminária tem duas luzes no nó `Luz`: uma ilumina o refletor, a outra a parede e o carro. Para apagar, esconda `Luz` e zere `energia` na lâmpada e no vidro.
- Os pesos do vértice são: vermelho = desgaste, verde = abertura, azul = emissão, alfa = segunda cor (0 pinta letra e friso).
- Vidro não enxerga outro vidro atrás dele. Por isso a lâmpada é leitosa e opaca.
- A física usa o motor Jolt. Com o motor padrão da Godot, a xícara afundava 5 mm no pires.
- A simplificação automática de malha (LOD) está desligada na importação, porque apagava o friso da louça. Se o desempenho da etapa 2 pedir, religue peça por peça e confira as folhas.
- Placa, janela, porta e cacos da xícara estão perto do limite de 8.000 triângulos. A poltrona tem limite próprio de 15.000 e usa quase tudo.
- A linha de baixo da folha aprovada da porta é antiga: a luminária ali tem outra luz. A folha da própria luminária está certa.
- `noise_vector`, do Blender, muda com o relógio. Fixe a semente com `noise.seed_set`.
- O verniz reflete o que estiver em volta. Sem `ReflectionProbe` no interior, com `blend_distance` 0, o jacarandá fica cinza. O carro da etapa 2 precisa disso.

**Melhoria que o `diretor-de-arte` apontou e ficou para depois:** as letras menores da placa viram ruído a mais de 3 m.
