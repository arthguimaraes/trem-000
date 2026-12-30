"""Poltrona de passageiro dos anos 50: assento baixo e fundo, laterais fechadas, braços grossos e encosto com apoio de cabeça.
Origem no chão, no meio da peça. Quem senta olha para -Y."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Matrix, Vector, noise

from kit import COSTAS, Malha, circulo, em, exportar, perto, retangulo
from padroes import CHANFRO_METAL, TRIANGULOS_POLTRONA

REDONDO = (45, 30, 15, 0)
VAO = 0.265  # meia largura entre os braços
GOMOS = 6
# Assento: caixa local e inclinação. O fundo é mais baixo que a frente.
ASSENTO = em(0, -0.080, 0.262, Matrix.Rotation(math.radians(-6), 4, "X"))
A_LARGO, A_FUNDO, A_GROSSO, A_RAIO = 2 * VAO - 0.006, 0.60, 0.165, 0.040
# Encosto reclinado.
ENCOSTO = em(0, 0.150, 0.345, Matrix.Rotation(math.radians(-19), 4, "X"))
E_LARGO, E_BASE, E_ALTO, E_GROSSO, E_RAIO = 2 * VAO - 0.006, -0.040, 0.760, 0.150, 0.042
APOIO = (0.535, 0.725)  # altura do apoio de cabeça
CORPO_Z, BRACO_Z = 0.088, 0.585


def rampa(v, a, b):
    t = min(1, max(0, (v - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ruga(p):
    """O couro nunca fica plano: ondula de leve, mais perto da costura."""
    return 0.0022 * noise.noise(p * 11) + 0.0009 * noise.noise(p * 37)


def sulco(x, largo, raio):
    """1 no fundo da costura entre dois gomos, 0 no meio do gomo."""
    meio = largo / 2 - raio
    return 0.0 if abs(x) >= meio else 1 - abs(math.sin(math.pi * (x + meio) / (2 * meio / GOMOS)))


def vivo(malha, contorno, matriz, cima, lados=6, raio=0.0042):
    """Cordão de couro que esconde a costura. `contorno` já vem na forma da almofada."""
    pontos = [matriz @ Vector(p) for p in contorno]
    malha.tubo(pontos, [(raio, raio, 2)] * len(pontos), "couro", lados=lados, cima=matriz.to_3x3() @ Vector(cima), desgaste=lambda p: 0.2)


def assento():
    a = Malha("assento", ASSENTO.translation)
    y0, y1 = -A_FUNDO / 2, A_FUNDO / 2

    def forma(p, n):
        # A frente cai em curva, para não prender a perna.
        p = p - Vector((0, 0, 0.030 * rampa(-p.y, 0.16, 0.30) * p.z / A_GROSSO))
        if n.z < 0.2:
            return p + n * (0.007 * max(0, 1 - abs(p.z / A_GROSSO - 0.45) * 2) + ruga(p))
        cheio = max(0, 1 - (2 * p.x / A_LARGO) ** 4) * max(0, 1 - (2 * p.y / A_FUNDO) ** 6)
        sentado = 0.016 * perto(p, (0, 0.03, p.z), (0.21, 0.20, 1))
        return p + Vector((0, 0, 0.026 * cheio - sentado - 0.010 * sulco(p.x, A_LARGO, A_RAIO) * min(1, cheio * 1.6) * rampa(p.y, y0 + 0.03, y0 + 0.13) + ruga(p)))

    uso = lambda p: 0.14 + 0.78 * perto(p, (0, -0.36, 0.43), (0.24, 0.12, 0.10)) + 0.35 * perto(p, (0, -0.04, 0.42), (0.2, 0.2, 0.1))
    a.almofada((-A_LARGO / 2, y0, 0), (A_LARGO / 2, y1, A_GROSSO), A_RAIO, (GOMOS * 7, 7, 1), "couro", forma, ASSENTO, uso, escondida=(2, 0))
    recuo = A_RAIO * 0.24
    borda = [(x, y, A_GROSSO - recuo - 0.030 * rampa(-y, 0.16, 0.30))
             for x, y in retangulo(A_LARGO - 2 * recuo, A_FUNDO - 2 * recuo, A_RAIO * 0.71, seg=4, lados=(4, 7))(0)]
    vivo(a, borda + borda[:1], ASSENTO, (0, 0, 1))
    return a


def curva_encosto(p):
    """Alarga acima dos braços, traz as abas para a frente na altura da cabeça e arredonda o topo."""
    x, y, z = p
    acima = rampa(z, 0.12, 0.50)
    lado = min(1, abs(x) / (E_LARGO / 2))
    x *= 1 + 0.150 * acima
    y -= 0.060 * rampa(z, 0.36, 0.56) * lado ** 3
    y -= 0.040 * rampa(z, 0.10, E_ALTO) * max(0, y / E_GROSSO)  # afina para cima
    z -= 0.034 * lado ** 3 * rampa(z, 0.55, E_ALTO)
    return Vector((x, y, z))


def encosto():
    e = Malha("encosto", ENCOSTO.translation)

    def forma(p, n):
        if n.y > -0.2:
            return curva_encosto(p) + n * ruga(p)
        z = (p.z - E_BASE) / (E_ALTO - E_BASE)
        cheio = max(0, 1 - (2 * p.x / E_LARGO) ** 4) * max(0, 1 - (2 * z - 1) ** 6)
        lombar = 0.024 * math.exp(-((p.z - 0.20) / 0.11) ** 2)
        # Os gomos morrem embaixo do apoio de cabeça.
        costura = 0.010 * sulco(p.x, E_LARGO, E_RAIO) * min(1, cheio * 1.6) * (1 - rampa(p.z, APOIO[0] - 0.04, APOIO[0]))
        return curva_encosto(p) - Vector((0, (0.012 + lombar) * cheio - costura + ruga(p), 0))

    uso = lambda p: 0.14 + 0.35 * perto(p, (0, 0.20, 0.66), (0.2, 0.15, 0.2)) + 0.4 * perto(p, (0, 0.46, 1.03), (0.30, 0.10, 0.06))
    e.almofada((-E_LARGO / 2, 0, E_BASE), (E_LARGO / 2, E_GROSSO, E_ALTO), E_RAIO, (GOMOS * 4, 1, 15), "couro", forma, ENCOSTO, uso)
    recuo, meio = E_RAIO * 0.29, (E_BASE + E_ALTO) / 2
    for y in (recuo, E_GROSSO - recuo):
        borda = [curva_encosto((x, y, meio + z)) for x, z in retangulo(E_LARGO - 2 * recuo, E_ALTO - E_BASE - 2 * recuo, E_RAIO * 0.71, seg=4, lados=(8, 15))(0)]
        vivo(e, borda + borda[:1], ENCOSTO, (0, 1, 0))

    # Apoio de cabeça: almofada solta, presa pela costura de baixo.
    z0, z1, largo, raio = *APOIO, 0.400, 0.030

    def macio(p, n):
        u, v = 2 * p.x / largo, 2 * (p.z - z0) / (z1 - z0) - 1
        cheio = max(0, 1 - u ** 4) * max(0, 1 - v ** 4)
        cabeca = 0.012 * perto(p, (0, p.y, (z0 + z1) / 2), (0.10, 1, 0.07))
        return curva_encosto(p) - Vector((0, 0.020 * cheio - cabeca + ruga(p), 0)) if n.y < -0.2 else curva_encosto(p) + n * ruga(p)

    cabelo = lambda p: 0.2 + 0.70 * perto(p, (0, 0.30, 0.94), (0.13, 0.14, 0.10))
    e.almofada((-largo / 2, -0.038, z0), (largo / 2, 0.030, z1), raio, (10, 1, 6), "couro", macio, ENCOSTO, cabelo, escondida=(1, 1))
    recuo = raio * 0.29
    borda = [curva_encosto((x, -0.038 + recuo, (z0 + z1) / 2 + z)) for x, z in retangulo(largo - 2 * recuo, z1 - z0 - 2 * recuo, raio * 0.71, seg=3, lados=(4, 6))(0)]
    vivo(e, borda + borda[:1], ENCOSTO, (0, 1, 0), raio=0.0036)

    # Alça para quem anda no corredor com o trem em movimento.
    fora = curva_encosto((0, E_GROSSO, 0.640)).y
    arco = [(-0.130, fora - 0.006, 0.640)] + [(-0.130 + 0.030 * (1 - math.cos(t)), fora + 0.006 + 0.030 * math.sin(t), 0.640) for t in (i * math.pi / 12 for i in range(7))]
    alca = arco + [(-x, y, z) for x, y, z in arco[::-1]]
    e.tubo([ENCOSTO @ Vector(p) for p in alca], [(0.0085, 0.0085, 2)] * len(alca), "cromo", lados=14, desgaste=lambda p: 0.75)
    for x in (-0.130, 0.130):
        e.pilha(circulo(0.018, 20), [(0, -0.008), (0, 0.003), (0.003, 0.005)], "cromo", matriz=ENCOSTO @ em(x, fora, 0.640, COSTAS))
    return e


def curva_lateral(p):
    """A lateral avança um pouco no alto e acompanha a inclinação do encosto atrás."""
    alto = (p.z - CORPO_Z) / (BRACO_Z - CORPO_Z)
    t = (p.y + 0.340) / 0.640
    return Vector((p.x, p.y - 0.030 * alto * (1 - t) + 0.115 * alto * t * t, p.z))


def estrutura():
    s = Malha("estrutura")
    # Pé de inox recuado, em cima da chapa que o parafusa no piso: o trem freia.
    s.pilha(retangulo(0.730, 0.640, 0.030, seg=6), [(0, 0), (0, 0.005), (CHANFRO_METAL, 0.006), (0.050, 0.006)], "inox_escovado",
            matriz=em(0, -0.020, 0), desgaste=lambda p: 0.45)
    chute = lambda p: 0.2 + 0.6 * perto(p, (0.05, -0.31, 0.05), (0.26, 0.05, 0.05))
    s.pilha(retangulo(0.670, 0.580, 0.040, seg=6, lados=(6, 4)), [(0, 0.004), (0, 0.020), (0, 0.092)], "inox_escovado", matriz=em(0, -0.020, 0), desgaste=chute)
    for x in (-0.345, 0, 0.345):
        for y in (-0.325, 0.285):
            s.parafuso(em(x * 0.985, y, 0.006), seg=14)

    # Corpo estofado sob o assento.
    pano = lambda p, n: p + n * ruga(p)
    canela = lambda p: 0.15 + 0.45 * perto(p, (0, -0.35, 0.16), (0.25, 0.08, 0.10))
    s.almofada((-0.285, -0.345, CORPO_Z), (0.285, 0.305, 0.290), 0.022, (1, 1, 1), "couro", pano, desgaste=canela, escondida=(2, 0))

    for lado in (-1, 1):
        x0, x1 = sorted((lado * (VAO + 0.006), lado * 0.383))
        centro = (x0 + x1) / 2

        def painel(p, n):
            bojo = 0.008 * max(0, 1 - ((p.y + 0.02) / 0.30) ** 4) * max(0, 1 - ((p.z - 0.29) / 0.20) ** 4)
            return curva_lateral(p) + n * (ruga(p) + bojo * (n.x * lado > 0.5))

        s.almofada((x0, -0.340, CORPO_Z), (x1, 0.300, 0.515), 0.030, (1, 8, 4), "couro", painel,
                   desgaste=lambda p: 0.14 + 0.35 * perto(p, (p.x, -0.34, 0.14), (1, 0.12, 0.08)), escondida=(2, 0))

        # Braço largo, que cai na ponta. A mão gasta a frente quando a pessoa se levanta.
        def braco(p, n):
            q = curva_lateral(p)
            q.z += 0.010 * rampa(p.y, 0.0, 0.30) - 0.014 * rampa(-p.y, 0.22, 0.40)
            return q + n * ruga(p) + Vector((0, 0, 0.009 * max(n.z, 0) * max(0, 1 - ((p.x - centro) / 0.07) ** 2)))

        mao = lambda p: 0.14 + 0.82 * perto(p, (centro, -0.40, 0.56), (0.08, 0.11, 0.07)) + 0.3 * perto(p, (centro, -0.12, 0.59), (0.06, 0.2, 0.04))
        s.almofada((centro - 0.068, -0.385, 0.470), (centro + 0.068, 0.300, BRACO_Z), 0.034, (3, 9, 1), "couro", braco, desgaste=mao, veio=1, angulos=REDONDO)
        # Friso cromado na frente da lateral, do pé até o braço.
        subida = [curva_lateral(Vector((centro, -0.3405, z))) for z in (0.100, 0.23, 0.36, 0.485)]
        s.tubo(subida, [(0.0040, 0.0190, 5)] * len(subida), "cromo", lados=12, cima=(1, 0, 0), desgaste=lambda p: 0.3)
        for z in (0.118, 0.440):
            p = curva_lateral(Vector((centro, -0.3445, z)))
            s.parafuso(em(*p, Matrix.Rotation(math.radians(90), 4, "X")), seg=14, raio=0.0036)
    return s


def gerar(saida):
    exportar(saida, [estrutura(), assento(), encosto()], (0.7934, 0.9226, 1.0548), limite=TRIANGULOS_POLTRONA)


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
