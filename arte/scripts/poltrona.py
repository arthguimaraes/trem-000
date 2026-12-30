"""Poltrona do trem: almofadas de couro em gomos, laterais de tubo cromado e braço de jacarandá.
Origem no chão, no meio da peça. Quem senta olha para -Y."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Matrix, Vector, noise

from kit import COSTAS, Malha, circulo, em, exportar, perto, retangulo
from padroes import CHANFRO_METAL, CHANFRO_MOVEL

LARGO, RAIO, GOMOS = 0.50, 0.030, 7
ASSENTO = em(0, -0.035, 0.305, Matrix.Rotation(math.radians(-4), 4, "X"))
ENCOSTO = em(0, 0.150, 0.400, Matrix.Rotation(math.radians(-14), 4, "X"))
FUNDO, GROSSO = 0.52, 0.135  # assento
ALTO, FINO = 0.66, 0.120  # encosto
LATERAL = 0.285
LADO = Matrix.Rotation(math.radians(90), 4, "Y")


def gomos(x, borda):
    """0 no fundo da costura entre dois gomos, 1 no meio do gomo. `borda` apaga os gomos perto do vivo."""
    meio = LARGO / 2 - RAIO
    if abs(x) >= meio:
        return 1.0
    return 1 - (1 - abs(math.sin(math.pi * (x + meio) / (2 * meio / GOMOS)))) * borda


def ruga(p):
    """O couro nunca fica plano: ondula de leve, mais perto da costura."""
    return 0.0022 * noise.noise(p * 11) + 0.0009 * noise.noise(p * 37)


def vivo(malha, largura, altura, matriz):
    """Cordão de couro que esconde a costura em volta da almofada."""
    recuo = RAIO * 0.29
    pontos = [(x, y, 0) for x, y in retangulo(largura - 2 * recuo, altura - 2 * recuo, RAIO * 0.71, seg=3, lados=(3, 3))(0)]
    pontos = [matriz @ Vector(p) for p in pontos + pontos[:1]]
    malha.tubo(pontos, [(0.0042, 0.0042, 2)] * len(pontos), "couro", lados=5, cima=(matriz.to_3x3() @ Vector((0, 0, 1))),
               desgaste=lambda p: 0.2)


def assento():
    a = Malha("assento", ASSENTO.translation)
    y0, y1 = -FUNDO / 2, FUNDO / 2

    def forma(p, n):
        if n.z < 0.2:
            return p + n * (0.006 * max(0, 1 - abs(p.z / GROSSO - 0.45) * 2) + ruga(p))
        cheio = max(0, 1 - (2 * p.x / LARGO) ** 4) * max(0, 1 - (2 * p.y / FUNDO) ** 4)
        # Fundo onde a pessoa senta, a um palmo do encosto.
        sentado = 0.016 * perto(p, (0, 0.06, p.z), (0.21, 0.20, 1))
        return p + Vector((0, 0, 0.022 * cheio - sentado - 0.010 * (1 - gomos(p.x, min(1, cheio * 1.6))) + ruga(p)))

    uso = lambda p: 0.16 + 0.55 * perto(p, (0, -0.27, 0.45), (0.24, 0.16, 0.10)) + 0.35 * perto(p, (0, 0.03, 0.44), (0.2, 0.2, 0.1))
    a.almofada((-LARGO / 2, y0, 0), (LARGO / 2, y1, GROSSO), RAIO, (GOMOS * 4, 6, 1), "couro", forma, ASSENTO, uso, escondida=(2, 0))
    vivo(a, LARGO, FUNDO, ASSENTO @ em(0, 0, GROSSO - RAIO * 0.29))
    return a


def encosto():
    e = Malha("encosto", ENCOSTO.translation)

    def forma(p, n):
        if n.y > -0.2:
            return p + n * ruga(p)
        z = p.z / ALTO
        cheio = max(0, 1 - (2 * p.x / LARGO) ** 4) * max(0, 1 - (2 * z - 1) ** 4)
        lombar = 0.020 * math.exp(-((z - 0.30) / 0.16) ** 2) + 0.012 * math.exp(-((z - 0.88) / 0.09) ** 2)
        costas = 0.008 * perto(p, (0, p.y, 0.40), (0.20, 1, 0.14))
        return p - Vector((0, (0.010 + lombar) * cheio - costas - 0.010 * (1 - gomos(p.x, min(1, cheio * 1.6))) + ruga(p), 0))

    uso = lambda p: 0.14 + 0.6 * perto(p, (0, 0.24, 1.0), (0.15, 0.14, 0.10)) + 0.3 * perto(p, (0, 0.18, 0.72), (0.2, 0.15, 0.2))
    e.almofada((-LARGO / 2, 0, 0.005), (LARGO / 2, FINO, ALTO), RAIO, (GOMOS * 4, 1, 8), "couro", forma, ENCOSTO, uso, escondida=(1, 1))
    vivo(e, LARGO, ALTO - 0.005, ENCOSTO @ em(0, RAIO * 0.29, ALTO / 2 + 0.0025, Matrix.Rotation(math.radians(90), 4, "X")))
    # Casco de chapa pintada: é o que o passageiro de trás vê.
    chute = lambda p: 0.15 + 0.6 * perto(p, (0.05, p.y, 0.48), (0.2, 1, 0.12))
    e.pilha(retangulo(LARGO - 0.012, ALTO - 0.02, 0.028, seg=3, lados=(3, 4)), [(0.004, -0.004), (0, 0), (0, 0.006), (0.004, 0.010), (0.012, 0.012)],
            "ferro_pintado", matriz=ENCOSTO @ em(0, FINO, ALTO / 2 + 0.002, COSTAS), desgaste=chute)
    for x in (-0.215, 0.215):
        for z in (0.045, 0.62):
            e.parafuso(ENCOSTO @ em(x, FINO + 0.012, z, COSTAS))
    # Alça para quem anda no corredor com o trem em movimento.
    fora = FINO + 0.012
    alca = [(-0.11, fora - 0.002, 0.575), (-0.11, fora + 0.018, 0.575), (-0.104, fora + 0.030, 0.575), (-0.09, fora + 0.035, 0.575), (0, fora + 0.036, 0.575),
            (0.09, fora + 0.035, 0.575), (0.104, fora + 0.030, 0.575), (0.11, fora + 0.018, 0.575), (0.11, fora - 0.002, 0.575)]
    e.tubo([ENCOSTO @ Vector(p) for p in alca], [(0.0085, 0.0085, 2)] * len(alca), "cromo", lados=8, desgaste=lambda p: 0.75)
    for x in (-0.11, 0.11):
        e.pilha(circulo(0.016, 14), [(0, -0.001), (0, 0.002), (0.003, 0.004)], "cromo", matriz=ENCOSTO @ em(x, fora, 0.575, COSTAS))
    return e


def curva(pontos, raio, seg=4):
    """Caminho com os cantos arredondados."""
    saida = [Vector(pontos[0])]
    for a, b, c in zip(pontos, pontos[1:], pontos[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        entra, sai = b + (a - b).normalized() * raio, b + (c - b).normalized() * raio
        saida += [entra.lerp(b, t).lerp(b.lerp(sai, t), t) for t in (i / seg for i in range(seg + 1))]
    return saida + [Vector(pontos[-1])]


def estrutura():
    s = Malha("estrutura")
    # Quadro que carrega as almofadas, com a testeira de inox na frente.
    s.caixa((-0.235, -0.240, -0.040), (0.235, 0.268, 0.002), "ferro_pintado", CHANFRO_MOVEL, matriz=ASSENTO)
    s.caixa((-0.237, -0.2430, -0.037), (0.237, -0.2395, 0.0), "inox_escovado", CHANFRO_METAL, veio=0, divisoes=(6, 1, 1), matriz=ASSENTO,
            desgaste=lambda p: 0.3 + 0.6 * perto(p, (0, p.y, 0.27), (0.2, 1, 0.05)))
    for x in (-0.17, 0.17):  # braços que seguram o encosto
        s.caixa((x - 0.016, FINO + 0.0115, -0.120), (x + 0.016, FINO + 0.0185, 0.130), "ferro_pintado", CHANFRO_MOVEL, matriz=ENCOSTO)
        s.caixa((x - 0.016, 0.262, -0.034), (x + 0.016, 0.292, -0.010), "ferro_pintado", CHANFRO_MOVEL, matriz=ASSENTO)
        for z in (0.07,):
            s.parafuso(ENCOSTO @ em(x, FINO + 0.0185, z, COSTAS))
    for lado in (-1, 1):
        x = lado * LATERAL
        frente, tras = (-0.225, 0.262), (0.215, 0.262)
        caminho = curva([(x, frente[0], 0.004), (x, -0.262, 0.563), (x, 0.140, 0.563), (x, tras[1], 0.004)], 0.075)
        s.tubo(caminho, [(0.0080, 0.0140, 2.6)] * len(caminho), "cromo", lados=10, cima=(1, 0, 0), desgaste=lambda p: 0.25)
        # Buchas que prendem o quadro no tubo.
        for y, z in ((-0.243, 0.301), (0.207, 0.269)):
            a, b = sorted((lado * 0.232, x))
            s.pilha(circulo(0.0115, 10), [(0.001, 0), (0, 0.001), (0, b - a - 0.001), (0.001, b - a)], "cromo", matriz=em(a, y, z, LADO))
            s.parafuso(em(x + lado * 0.0135, y, z, Matrix.Rotation(math.radians(90 * lado), 4, "Y")), raio=0.0055)
        for y in (frente[0], tras[1]):  # sapatas parafusadas no piso: o trem freia
            s.pilha(retangulo(0.044, 0.110, 0.012, seg=2), [(0, 0), (0, 0.004), (CHANFRO_METAL, 0.005), (0.004, 0.005)], "inox_escovado",
                    matriz=em(x, y, 0), desgaste=lambda p: 0.5)
            for dy in (-0.040, 0.040):
                s.parafuso(em(x, y + dy, 0.005))
        # Braço de madeira. A mão gasta a ponta quando a pessoa se levanta.
        mao = lambda p: 0.1 + 0.8 * perto(p, (x, -0.285, 0.60), (0.05, 0.085, 0.05)) + 0.35 * perto(p, (x, -0.08, 0.60), (0.05, 0.2, 0.04))
        s.almofada((x - 0.026, -0.300, 0.5735), (x + 0.026, 0.120, 0.6015), 0.0125, (1, 5, 1), "jacaranda_verniz",
                   lambda p, n: p + Vector((0, 0, 0.004 * max(n.z, 0) * (1 - ((p.x - x) / 0.026) ** 2))), desgaste=mao, veio=1)
    return s


def gerar(saida):
    exportar(saida, [estrutura(), assento(), encosto()], (0.622, 0.7606, 1.0343))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
