# Desempenho

Comando: `godot --path jogo --script res://ferramentas/desempenho.gd`. Leva cerca de 40 segundos. Feche outros programas pesados e rode duas vezes.

Ele desenha em 1920 × 1080, sem limite de quadros, em um percurso fixo de câmera de 15 segundos. Mede o projeto como está e depois com MSAA 4x e SMAA, o mínimo da seção 7.10.

## Fim da etapa 1: `prova_encaixe.tscn`

Cada célula traz todas as rodadas. "1% piores" é a média do 1% de quadros mais lentos.

| Medida | Meta | RX 7600, como está | RX 7600, MSAA 4x com SMAA | RTX 3060 Ti, como está | RTX 3060 Ti, MSAA 4x com SMAA |
|---|---|---|---|---|---|
| Quadros por segundo, média | 60 | 257, 239 e 236 | 190, 145 e 194 | 219 e 215 | 181 e 178 |
| Quadros por segundo, 1% piores | 50 | 191, 71 e **48** | 85, 132 e 119 | 160 e 126 | 104 e 130 |
| Pior quadro isolado | sem meta | 8,6, 68,6 e 69,8 ms | 43,7, 8,5 e 16,7 ms | 6,4 e 20,5 ms | 18,2 e 8,1 ms |
| Tempo da placa por quadro | sem meta | 3,64, 3,78 e 3,83 ms | 4,98, 6,80 e 4,90 ms | 4,15 e 4,21 ms | 5,08 e 5,17 ms |
| Memória de vídeo | 5 GB | 1,02 GB | 1,21 GB | 1,01 GB | 1,21 GB |
| Triângulos visíveis | 1,5 milhão | 177 mil | 177 mil | 177 mil | 177 mil |

Medido em 30/12/2026, com Ryzen 5 3500X e Godot 4.8. Drivers: Adrenalin 26.12.1 na RX 7600 e 621.47 na RTX 3060 Ti. A RTX 3060 Ti saiu do PC e fica como histórico. A medição na RTX 4060 Ti ainda será feita.

**Engasgos na RX 7600:** em uma das três rodadas, o 1% pior ficou abaixo da meta. Os trechos lentos aparecem em momentos diferentes a cada rodada e ficam perto de 16 ms, o ritmo da tela, sem a placa nem o processador ocupados. A suspeita é a forma como o Windows ou o driver apresenta a janela. Não foi confirmada. O Arthur deixou desempenho e otimização para depois.

**O que isto não prova:** a cena é um trecho de carro com três poltronas, seis luminárias e uma porta. Ainda não tem reflexo planar, piso molhado, névoa, god rays, bloom, física em movimento, partículas nem autômatos. A F19 pede a sala de prova da etapa 2 e continua aberta.
