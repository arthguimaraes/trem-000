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

## Etapa 2, primeira parte: antisserrilhado e reflexo

Medido em 30/12/2026 na RX 7600, em 1920 × 1080, com um comando por vez e uma rodada de cada.

- Métodos: `godot --path jogo --script res://ferramentas/desempenho.gd -- metodos`
- Reflexo: o mesmo comando com `-- reflexo`
- Nitidez e cintilação: `uv run --no-project --with numpy --with pillow python ferramentas/serrilhado.py`
- Pontos nas bordas: `uv run --no-project --with numpy --with pillow python ferramentas/pontos.py PROJETO_ANTES`, em que `PROJETO_ANTES` é uma cópia do projeto sem as correções.

### Custo de cada método, em `prova_encaixe.tscn`

| Método | Placa por quadro | Média | 1% piores | Memória de vídeo |
|---|---|---|---|---|
| Sem | 5,28 ms | 179 q/s | 106 q/s | 1,15 GB |
| MSAA 4x com SMAA | 6,56 ms | 147 q/s | 107 q/s | 1,34 GB |
| **MSAA 8x, escolhido** | 7,30 ms | 132 q/s | 95 q/s | 1,45 GB |
| MSAA 8x com SMAA | 7,52 ms | 128 q/s | 91 q/s | 1,48 GB |
| TAA | 5,69 ms | 168 q/s | 113 q/s | 1,20 GB |

O MSAA 8x custava 5,61 ms antes das correções. A diferença vem do mapa de sombra de 8192 com filtro alto.

### Qualidade de cada método

"Erro" é a distância até uma referência desenhada em 4K. "Pisca" é a parte dos pixels que muda de forma brusca entre quadros. Menor é melhor. Nitidez 1,00 é a da referência.

| Método | Erro parada | Erro andando | Pisca andando | Nitidez andando |
|---|---|---|---|---|
| Sem | 4,11 | 4,08 | 1,22% | 1,06 |
| MSAA 4x com SMAA | 3,28 | 3,25 | 0,68% | 0,99 |
| **MSAA 8x** | 3,03 | 3,02 | 0,50% | 1,00 |
| MSAA 8x com SMAA | 3,21 | 3,17 | 0,60% | 0,99 |
| TAA | 3,13 | 4,48 | 1,31% | 0,72 |

### Pontos nas bordas, com a câmera andando a 0,5 m/s

Média de pixels tracejados por recorte de 120 × 80, em 30 quadros. As cinco primeiras colunas são o projeto sem as correções. A contagem serve para comparar colunas da mesma linha; a prova é a sequência em `capturas/etapa2/pontos_antes_depois/`.

| Ponto | Sem | 4x com SMAA | 8x | 8x com SMAA | TAA | Corrigido, 8x | Corrigido, 4x com SMAA |
|---|---|---|---|---|---|---|---|
| Moldura e peitoril | 48,3 | 18,7 | 34,5 | 23,0 | 10,4 | **2,4** | 4,5 |
| Friso da parede | 17,8 | 8,9 | 13,7 | 8,8 | 2,5 | **1,4** | 1,0 |
| Peitoril a 1 m | 53,4 | 15,3 | 5,7 | 19,1 | 3,8 | **1,5** | 6,7 |
| Grelha no reflexo | 3,8 | 0,9 | 2,7 | 1,6 | 0,0 | **0,0** | 0,2 |
| Almofada da porta | 2,7 | 2,3 | 2,4 | 2,4 | 0,1 | **0,0** | 0,1 |
| Alto da janela | 4,5 | 3,2 | 4,0 | 2,7 | 2,0 | **0,9** | 1,8 |
| Canto do teto | 5,6 | 3,5 | 2,3 | 2,5 | 1,1 | **1,2** | 1,3 |
| Friso do teto | 18,0 | 1,7 | 2,4 | 1,9 | 1,2 | **0,7** | 0,7 |
| Grelha da porta | 46,6 | 31,3 | 28,7 | 27,2 | 33,8 | **9,5** | 10,3 |
| Grelha do teto | 34,4 | 30,1 | 30,9 | 30,1 | 30,6 | **34,9** | 40,5 |
| Luminária | 22,6 | 10,2 | 13,0 | 10,7 | 6,9 | **12,4** | 14,6 |
| Maçaneta e batente | 9,7 | 7,6 | 7,1 | 7,1 | 7,8 | **4,8** | 6,1 |
| Porta no reflexo | 6,2 | 3,4 | 5,8 | 3,7 | 0,8 | **3,2** | 2,8 |
| Pé da poltrona | 4,3 | 3,2 | 3,6 | 3,1 | 1,6 | **2,7** | 2,2 |

A contagem inclui pontos claros e pontos escuros.

**O que não melhorou, de 8x para corrigido:** a grelha do teto piorou, de 30,9 para 34,9. O defeito ali é a sombra que uma lâmina faz na outra, fina demais para o mapa de sombra. Sem essa sombra os dentes somem, mas a grelha fica mais clara: veja `grelha_teto_opcao.png`. A luminária (13,0 e 12,4) e o pé da poltrona (3,6 e 2,7) quase não mudaram.

### Reflexo planar, em `prova_reflexo.tscn`

| Medida | Reflexo desligado | Reflexo ligado |
|---|---|---|
| Placa por quadro | 8,31 e 8,34 ms | 8,34 e 8,32 ms, mais 1,08 e 1,09 ms do reflexo |
| Média | 114 e 116 q/s | 103 e 103 q/s |
| 1% piores | **36** e 105 q/s | 78 e 79 q/s |
| Pior quadro isolado | 52,2 e 10,1 ms | 14,6 e 14,6 ms |
| Memória de vídeo | 1,45 e 1,69 GB | 1,75 e 1,75 GB |

O quadro de 52,2 ms está no primeiro trecho, com o reflexo ainda desligado.

Os custos desta seção foram medidos antes das últimas correções (peso preso no shader, folga na troca e dois perfis de longe). Falta repetir.

**O que isto não prova:** só uma janela tem reflexo, e a cena não tem piso molhado, névoa, raios nem bloom. A resolução de 2560 × 1440 e a RTX 4060 Ti não foram medidas.
