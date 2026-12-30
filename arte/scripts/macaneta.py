"""Maçaneta única do trem. Origem no eixo da alavanca, na face da porta. A alavanca aponta para a dobradiça."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import FRENTE, Malha, circulo, em, exportar, perto, retangulo
from padroes import CHANFRO_METAL as C

LARGURA, ALTURA = 0.046, 0.200  # espelho
DESCE = 0.045  # do eixo da alavanca ao meio do espelho
CHAVE = -0.088  # quadrado de serviço, 88 mm abaixo do eixo
FACE = 0.0043  # saliência do espelho
QUADRADO = 0.008


def gerar(saida):
    espelho = Malha("espelho")
    # A mão bate no espelho logo abaixo da alavanca, e a chave risca em volta do quadrado.
    uso = lambda p: max(0.75 * perto(p, (0, 0, -0.04), (0.05, 0.05, 0.05)), 0.7 * perto(p, (0, 0, CHAVE), 0.035)) + 0.12
    espelho.pilha(retangulo(LARGURA, ALTURA, 0.006, lados=(4, 16)),
                  [(0, 0), (0, 0.0034 - C), (0.3 * C, 0.0034 - 0.3 * C), (C, 0.0034), (0.0030, 0.0034), (0.0034, 0.0041),
                   (0.0042, FACE), (0.0120, FACE), (0.0190, FACE)],
                  "cromo", matriz=em(0, 0, -DESCE, FRENTE), desgaste=uso)
    espelho.pilha(circulo(0.0165, 56),
                  [(0, FACE - 0.001), (0, 0.0072), (0.0004, 0.0081), (0.0013, 0.0085), (0.0040, 0.0085),
                   (0.0046, 0.0092), (0.0052, 0.0094)],
                  "cromo", matriz=em(0, 0, 0, FRENTE), desgaste=lambda p: 0.35)
    # Fechadura de serviço: a chave da tripulação encaixa por fora do pino quadrado.
    espelho.pilha(circulo(0.0125, 40),
                  [(0, FACE - 0.001), (0, 0.0098), (0.0005, 0.0108), (0.0014, 0.0112), (0.0030, 0.0112),
                   (0.0036, 0.0106), (0.0038, FACE - 0.001)],
                  "cromo", anel=True, matriz=em(0, 0, CHAVE, FRENTE), desgaste=lambda p: 0.6)
    q = QUADRADO / 2
    espelho.caixa((-q, -q, FACE - 0.001), (q, q, 0.0095), "inox_escovado", C, matriz=em(0, 0, CHAVE, FRENTE),
                  desgaste=lambda p: 0.7)
    for z, giro in ((0.0445, 0.35), (-0.1345, 1.9)):
        espelho.parafuso(em(0, -FACE, z, FRENTE), giro, seg=24)

    alavanca = Malha("alavanca", (0, -FACE, 0))
    raio, reto, fim = 0.016, -0.0340, -0.1130
    caminho, secoes = [], []

    def ponto(x, y, a, b, e=2.0):
        caminho.append((x, y, 0))
        secoes.append((a, b, e))

    ponto(0, -0.0088, 0.0098, 0.0098)
    ponto(0, -0.0150, 0.0098, 0.0098)
    ponto(0, -0.0160, 0.0088, 0.0088)
    ponto(0, -0.0168, 0.0084, 0.0084)
    ponto(0, -0.0260, 0.0080, 0.0084)
    for i in range(9):  # cotovelo
        ang = math.pi / 2 * i / 8
        t = i / 8
        ponto(-raio * (1 - math.cos(ang)), reto - raio * math.sin(ang), 0.0080 - 0.0018 * t, 0.0084 + 0.0006 * t, 2 + 0.3 * t)
    for i in range(1, 13):  # cabo: abre na altura e curva de leve para fora
        t = i / 12
        ponto(-raio + (fim + raio) * t, reto - raio - 0.0022 * math.sin(math.pi * t), 0.0062 - 0.0010 * t, 0.0090 + 0.0024 * t, 2.3)
    for i in range(1, 8):  # ponta volta para a porta, para não prender na roupa
        ang = math.pi / 2 * i / 7
        ponto(fim - 0.0085 * math.sin(ang), reto - raio + 0.0085 * (1 - math.cos(ang)), 0.0052, 0.0114, 2.3)
    x, y = caminho[-1][:2]
    for avanco, escala in ((0.0024, 0.97), (0.0040, 0.86), (0.0050, 0.66), (0.0055, 0.38)):
        ponto(x, y + avanco, 0.0052 * escala, 0.0114 * (0.55 + 0.45 * escala), 2.3)
    # A palma pega no cabo por cima e o polegar na frente, da metade para a ponta.
    pega = lambda p: max(0.95 * perto(p, (-0.082, -0.053, 0.004), (0.048, 0.03, 0.03)), 0.3 * perto(p, (0, -0.045, 0), 0.03))
    alavanca.tubo(caminho, secoes, "cromo", lados=28, desgaste=pega)
    # Pino que prende a alavanca no eixo quadrado.
    alavanca.pilha(circulo(0.0019, 12), [(0, 0), (0, 0.0009), (0.0005, 0.0013), (0.0011, 0.0014)], "inox_escovado",
                   matriz=em(0, -0.0212, 0.0080), desgaste=lambda p: 0.3)

    exportar(saida, [espelho, alavanca], (0.150, 0.058, ALTURA))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
