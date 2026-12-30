# Luminária de parede

Script: `arte/scripts/luminaria.py`. Cena com a luz: `jogo/pecas/luminaria.tscn`.

1. **Para que serve?** Ilumina corredor e cabine em 2700 K. O vidro canelado espalha a luz e não ofusca quem está sentado.
2. **Como está presa?** Dois parafusos no fundo da caixa vão na parede. O aro é articulado em cima e fecha com dois parafusos embaixo, sobre uma junta de borracha. Quatro presilhas seguram o vidro no aro.
3. **Quem gastou?** Quem troca a lâmpada. Os dedos seguram o aro por baixo, perto dos parafusos, e as fendas têm marca de chave.
4. **E se eu remover?** O carro fica escuro, e o jogador perde a lâmpada como objeto que se apaga, se troca e se quebra.

**Medidas:** 243 × 139 × 61 mm, 27 caneluras de 8 mm. Nós: `base`, `refletor`, `aro`, `vidro` (preso ao aro) e `lampada`. Para abrir o aro, `rotation.x` negativo. Para apagar, `energia` em 0 no vidro e na lâmpada, e o nó `Luz` invisível. Ele tem duas luzes: `Dentro` ilumina só o refletor, a lâmpada e o vidro, e `Sala` fica à frente do vidro e ilumina a parede e o carro.

**Referências:**
- Trem francês, anos 1940: https://www.1stdibs.com/furniture/lighting/sconces-wall-lights/1940s-french-train-wall-ceiling-lamps-lights-various-quantities-available/id-f_18094952. Moldura arredondada com vidro prismático.
- Carros Pullman de Henry Dreyfuss: https://www.1stdibs.com/furniture/lighting/sconces-wall-lights/henry-dreyfuss-wall-lamps-art-deco-20th-century-ltd-pullman-train-cars/id-f_5566263. Vidro entre peças cromadas.
- Corredor de carro-leito alemão: https://commons.wikimedia.org/wiki/File:Fotothek_df_roe-neg_0006234_024_Innenansicht_des_Gangs_in_einem_Schlafwagen.jpg. Luminária com aro parafusado.
