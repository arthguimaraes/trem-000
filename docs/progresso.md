# Progresso

**Etapa atual:** 1, modelos-padrão. Parada à espera da aprovação das seis peças novas pelo Arthur.

**Pronto:**
- Medidas, paleta e doze materiais (F06 e F07).
- Maçaneta, porta interna e luminária. O Arthur aprovou o estilo delas.
- Parafuso, rebite, poltrona, janela, módulos de parede e teto, xícara com pires e placa esmaltada: script, ficha e folha em `capturas/etapa1/`. O `diretor-de-arte` revisou, e o que ele barrou foi corrigido. Ele não reviu as correções.
- Xícara e pires com física, som de contato e cacos. O teste da louça roda na verificação: parada no pires ela não anda, de 2 cm não quebra e de 1 m quebra.
- `jogo/cenas/prova_encaixe.tscn` monta um trecho de carro para conferir as junções. A luz é provisória.
- `ferramentas/aprovar.py` e a proteção pelo manifesto. Testado em uma cópia: acusa o aprovado alterado e volta a passar quando ele é restaurado.

**Falta na etapa 1:**
- O Arthur aprovar as seis peças e rodar `ferramentas/aprovar.py`. O Claude não grava em `arte/aprovados/`.
- Depois disso, ver a verificação falhar com um aprovado alterado e marcar F08 e F09.

**Falta decidir (Arthur):**
- O computador tem uma RTX 5060, e a especificação cita a RTX 4060 Ti. Isso pesa nas metas de desempenho da etapa 2.

**Próximo passo:** com as peças congeladas, fechar F08 e F09 e abrir a etapa 2.

**Bom saber:**
- Os pesos do vértice são: vermelho = desgaste, verde = abertura, azul = emissão, alfa = segunda cor (0 pinta letra e friso).
- Vidro não enxerga outro vidro atrás dele. Por isso a lâmpada é leitosa e opaca.
- A física usa o motor Jolt. Com o motor padrão da Godot, a xícara afundava 5 mm no pires.
- A simplificação automática de malha (LOD) está desligada na importação, porque apagava o friso da louça. Se o desempenho da etapa 2 pedir, religue peça por peça e confira as folhas.
- Poltrona, placa, janela e cacos da xícara estão perto do limite de 8.000 triângulos.
- `noise_vector`, do Blender, muda com o relógio. Fixe a semente com `noise.seed_set`.
- A curva do tubo da poltrona mostra facetas a 60 cm, e a placa a 25 cm. Ficaram assim pelo limite de triângulos.
