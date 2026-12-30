"""Medidas, paleta e limites das seções 6 e 7. Nenhum script de modelo repete um destes números. Tudo em metros."""

GRADE = 0.25
CARRO = (20.0, 2.80, 2.35)  # por dentro: comprimento, largura, altura
CORREDOR = 0.80
PORTA_LARGURA = 0.65
PORTA_ALTURA = 1.95
OLHOS = 1.65

# Módulos do carro. O teto fecha em curva, e a curva começa no alto da parede.
MODULO = 5 * GRADE  # largura de um módulo de parede e de teto
CURVA_TETO = GRADE
PAREDE_ALTURA = CARRO[2] - CURVA_TETO
PAREDE_ESPESSURA = 0.09
JANELA = (0.90, 0.70, 1.32)  # vão na parede: largura, altura e altura do centro

CHANFRO_METAL = 0.001
CHANFRO_MOVEL = 0.002
CHANFRO_ESTRUTURA = 0.004

# Nível de detalhe (seção 7.10): o que é menor que isto some no modelo de longe, `<peça>_longe.glb`.
# A troca acontece a 1 m, em jogo/scripts/nivel_detalhe.gd. Ali, 2,5 mm ocupam 2 pixels em 1080p.
LONGE = 0.0025
PECAS_LONGE = ("janela", "luminaria", "modulo_parede", "modulo_teto", "poltrona", "porta_interna")

TEXTURA_CENARIO = 512  # px/m
TEXTURA_PERTO = 1024

TRIANGULOS_OBJETO = (500, 8000)
TRIANGULOS_POLTRONA = (500, 15000)  # exceção aprovada pelo Arthur: a peça grande que se vê de perto
TRIANGULOS_AUTOMATO = 40000

PALETA = {
    "inox": "#B9BCBA",
    "jacaranda": "#3B2018",
    "verde_garrafa": "#1F3A30",
    "creme": "#D9CDB0",
    "ambar": "#E6A24A",
    "vermelho_sinal": "#A3211C",
    "azul_noite": "#0E1822",
}

# Os doze da seção 6.4 e a cor da paleta que cada um usa. Um 13º exige aprovação do Arthur.
MATERIAIS = {
    "inox_escovado": "inox",
    "cromo": "inox",
    "ferro_pintado": "creme",
    "esmalte": "creme",
    "jacaranda_verniz": "jacaranda",
    "laminado": "creme",
    "couro": "verde_garrafa",
    "tecido": "verde_garrafa",
    "borracha": "azul_noite",
    "vidro": "inox",
    "papel": "creme",
    "piso_borracha": "verde_garrafa",
}
