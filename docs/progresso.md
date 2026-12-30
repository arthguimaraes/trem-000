# Progresso

**Etapa atual:** 1, modelos-padrão. Parada à espera da aprovação da nova poltrona.

**Pronto:**
- Medidas, paleta e doze materiais (F06 e F07).
- Onze peças aprovadas pelo Arthur e congeladas em `arte/aprovados/`: maçaneta, porta interna, luminária, parafuso, rebite, janela, módulos de parede e teto, xícara, pires e placa.
- Poltrona refeita a partir de três fotos reais, com os links na ficha: `capturas/etapa1/poltrona.png` e, dentro do carro, `encaixe.png`. Falta o Arthur aprovar.
- Couro com grão fino. Esmalte, ferro pintado e laminado separados pelo brilho e pela superfície: veja `tres_cremes.png`.
- Xícara e placa com o nome Gray Coast Railway; a placa está em inglês.
- Quadros em ordem em `porta_abrindo/` e `xicara_quebrando/`, gravados por `jogo/ferramentas/sequencia.gd`.
- Xícara e pires com física, som de contato e cacos. O teste da louça roda na verificação: parada no pires ela não anda, de 2 cm não quebra e de 1 m quebra.
- `jogo/cenas/prova_encaixe.tscn` monta um trecho de carro para conferir as junções. A luz é provisória.
- `ferramentas/aprovar.py` e a proteção pelo manifesto. Testado em uma cópia: acusa o aprovado alterado e volta a passar quando ele é restaurado.

**Falta na etapa 1:**
- O Arthur aprovar a poltrona e rodar `ferramentas/aprovar.py poltrona`. O Claude não grava em `arte/aprovados/`. Isso fecha a F08.
- F09: ver a verificação falhar com um aprovado alterado. A regra que protege `aprovados/` barra o Claude até em uma cópia do projeto; o Arthur faz o teste ou autoriza outro jeito.

**Para a etapa 2, pedido pelo Arthur:**
- Bancada da louça: xícara e pires quebrados ficaram para lá. Corrigir a faixa verde na fratura, acrescentar o pó branco e impedir que a xícara suba ao bater.
- Cena de encaixe: luz menos uniforme, com áreas de sombra; rodapé e batente encostando sem fresta; variação entre os painéis. Janela, módulos e porta estão congelados: o que exigir mudar o modelo precisa de nova aprovação.

**Falta decidir (Arthur):**
- O Arthur vai trocar a `ESPECIFICACAO.md`. As decisões já tomadas estão em `docs/decisoes.md`.
- O sistema mostra uma RTX 3060 Ti de 8 GB. Uma anotação antiga dizia RTX 5060, e a especificação cita a RTX 4060 Ti. Isso pesa nas metas de desempenho da etapa 2.

**Próximo passo:** com a poltrona congelada, fechar F08 e F09 e abrir a etapa 2, depois de ler a especificação nova.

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
