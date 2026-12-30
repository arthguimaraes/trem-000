"""Medidas, paleta e limites das seções 6 e 7. Nenhum script de modelo repete um destes números. Tudo em metros."""

GRADE = 0.25
CARRO = (20.0, 2.80, 2.35)  # por dentro: comprimento, largura, altura
CORREDOR = 0.80
PORTA_LARGURA = 0.65
PORTA_ALTURA = 1.95
OLHOS = 1.65

CHANFRO_METAL = 0.001
CHANFRO_MOVEL = 0.002
CHANFRO_ESTRUTURA = 0.004

TEXTURA_CENARIO = 512  # px/m
TEXTURA_PERTO = 1024

TRIANGULOS_OBJETO = (500, 8000)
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
