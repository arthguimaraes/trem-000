# Progresso

**Etapa atual:** 1, modelos-padrão. Parada à espera da aprovação do estilo pelo Arthur.

**Pronto:**
- `arte/padroes.py` com medidas, paleta e a lista dos doze materiais. Mudar uma medida muda todos os modelos (F06).
- Doze materiais em `jogo/materiais/`, vistos em esferas nas luzes neutra, âmbar e noturna (F07): `capturas/etapa1/materiais.png`.
- Maçaneta, porta interna e luminária, com script, ficha e folha de contato em `capturas/etapa1/`. O `diretor-de-arte` revisou as três, e o que barrava a entrega foi corrigido.
- O parafuso de fenda está em `arte/kit.py`, porque as três peças usam. Falta a ficha dele e o rebite.
- A verificação confere cor, metálico e nomes dos materiais, e se o desgaste chegou ao modelo.

**Falta na etapa 1:** modelos-padrão 3 e 5 a 9, `ferramentas/aprovar.py` e a proteção pelo manifesto (F08 e F09).

**Falta decidir (Arthur):**
- Aprovar o estilo das três peças.
- O computador tem uma RTX 5060, e a especificação cita a RTX 4060 Ti. Isso pesa nas metas de desempenho da etapa 2.

**Próximo passo:** com o estilo aprovado, criar `ferramentas/aprovar.py`, congelar as três peças e seguir para o parafuso com rebite e a poltrona.

**Bom saber:**
- Os pesos do vértice são: vermelho = desgaste, verde = abertura, azul = emissão. O material lê os três.
- Vidro não enxerga outro vidro atrás dele. Por isso a lâmpada é leitosa e opaca.
