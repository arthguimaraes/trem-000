# Parafuso de fenda

Script: `arte/scripts/parafuso.py`. Origem na face onde ele aperta.

1. **Para que serve?** Prende tudo o que alguém precisa abrir: espelho da maçaneta, aro da luminária, moldura da janela. O que nunca se abre leva rebite.
2. **Como está presa?** A cabeça oval assenta no rebaixo da chapa, e a rosca morde a estrutura. Quem gira é uma chave de fenda comum.
3. **Quem gastou?** A chave. O miolo da fenda fica riscado e fosco; a borda, onde ela não encosta, continua lisa.
4. **E se eu remover?** O jogador perde o sinal de que uma peça se desmonta. É a diferença entre parafuso e rebite que conta isso a ele.

**Medidas:** cabeça de 8,4 mm, haste de 4,2 mm, 25 mm de comprimento, rosca com passo de 1 mm. Nas peças montadas entra só a cabeça, por `Malha.parafuso()` em `arte/kit.py`, que sorteia o giro da fenda.

**Tamanhos montados:** a mesma forma, por `kit.py`, com cabeça de 8,4 mm no padrão, 7,2 mm no friso da poltrona e 6,8 mm na testa e na contratesta da porta.

**Referências:**
- Placa da Budd presa em madeira: https://commons.wikimedia.org/wiki/File:BUDD_Plate_(1).jpg. Quatro parafusos, cada fenda parada em um ângulo.
- Janela de trem com moldura aparafusada: https://commons.wikimedia.org/wiki/File:Reflection-in-train-window-2.jpg. Parafusos a espaços regulares em volta do canto redondo.
- Placa esmaltada de estação: https://commons.wikimedia.org/wiki/File:Enamel_station_sign,_relocated_(geograph_2585710).jpg. Fixação pela borda, com lascas em volta.
