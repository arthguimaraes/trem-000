# Progresso

**Etapa atual:** 1, modelos-padrão. Parada à espera da aprovação do Arthur: as seis peças novas, mais a porta e a luminária, que mudaram.

**Pronto:**
- Medidas, paleta e doze materiais (F06 e F07).
- Maçaneta, porta interna e luminária. O Arthur aprovou o estilo delas. A porta (veio, verniz e dobradiças) e a luminária (luz na parede) mudaram depois e precisam de nova aprovação: veja `porta_antes_depois.png` e `luminaria_antes_depois.png`.
- Parafuso, rebite, poltrona, janela, módulos de parede e teto, xícara com pires e placa esmaltada: script, ficha e folha em `capturas/etapa1/`. O `diretor-de-arte` revisou, e o que ele barrou foi corrigido. Ele não reviu as correções.
- Couro com grão fino. Esmalte, ferro pintado e laminado separados pelo brilho e pela superfície: veja `tres_cremes.png`.
- Xícara e placa com o nome Gray Coast Railway; a placa está em inglês.
- Quadros em ordem em `porta_abrindo/` e `xicara_quebrando/`, gravados por `jogo/ferramentas/sequencia.gd`.
- Xícara e pires com física, som de contato e cacos. O teste da louça roda na verificação: parada no pires ela não anda, de 2 cm não quebra e de 1 m quebra.
- `jogo/cenas/prova_encaixe.tscn` monta um trecho de carro para conferir as junções. A luz é provisória.
- `ferramentas/aprovar.py` e a proteção pelo manifesto. Testado em uma cópia: acusa o aprovado alterado e volta a passar quando ele é restaurado.

**Falta na etapa 1:**
- O Arthur aprovar as peças e rodar `ferramentas/aprovar.py`. O Claude não grava em `arte/aprovados/`.
- Depois disso, ver a verificação falhar com um aprovado alterado e marcar F08 e F09.

**Falta decidir (Arthur):**
- O Arthur vai trocar a `ESPECIFICACAO.md`. As decisões já tomadas estão em `docs/decisoes.md`.
- O sistema mostra uma RTX 3060 Ti de 8 GB. Uma anotação antiga dizia RTX 5060, e a especificação cita a RTX 4060 Ti. Isso pesa nas metas de desempenho da etapa 2.

**Próximo passo:** com as peças congeladas, fechar F08 e F09 e abrir a etapa 2, depois de ler a especificação nova.

**Bom saber:**
- `folha.py` grava duas folhas por vez. Cinco Godots juntas esgotaram a memória da placa de vídeo.
- A luminária tem duas luzes no nó `Luz`: uma ilumina o refletor, a outra a parede e o carro. Para apagar, esconda `Luz` e zere `energia` na lâmpada e no vidro.
- Os pesos do vértice são: vermelho = desgaste, verde = abertura, azul = emissão, alfa = segunda cor (0 pinta letra e friso).
- Vidro não enxerga outro vidro atrás dele. Por isso a lâmpada é leitosa e opaca.
- A física usa o motor Jolt. Com o motor padrão da Godot, a xícara afundava 5 mm no pires.
- A simplificação automática de malha (LOD) está desligada na importação, porque apagava o friso da louça. Se o desempenho da etapa 2 pedir, religue peça por peça e confira as folhas.
- Poltrona, placa, janela e cacos da xícara estão perto do limite de 8.000 triângulos.
- `noise_vector`, do Blender, muda com o relógio. Fixe a semente com `noise.seed_set`.
- A curva do tubo da poltrona mostra facetas a 60 cm, pelo limite de triângulos.
- O verniz reflete o que estiver em volta. Sem `ReflectionProbe` no interior, com `blend_distance` 0, o jacarandá fica cinza. O carro da etapa 2 precisa disso.

**Melhorias que o `diretor-de-arte` apontou e ficaram para depois:**
- A faixa verde da xícara quebrada tem um dente junto à fratura.
- Ao bater, a xícara sobe um pouco antes de se abrir, e falta o pó branco. Tratar junto com os estágios de dano, na etapa 2.
- As letras menores da placa viram ruído a mais de 3 m.
- O reflexo no braço da poltrona estoura contra a luz.
