"""Módulo de teto do carro: forro pintado, com os cantos em curva, e a saída de ar no meio.
Origem no meio do carro, na altura em que a parede termina. X corre ao longo do trem; o lado de dentro é o de baixo."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Matrix, Vector

from kit import LONGE, Malha, em, exportar, retangulo
from padroes import CARRO, CHANFRO_METAL as C, CURVA_TETO as R, MODULO

X, Y = MODULO / 2, CARRO[1] / 2
GROSSO, JUNTA = 0.030, 0.030
ABA = Y - R - 0.10  # onde o canto em curva encontra o forro plano
DUTO = (0.94, 0.17)  # saída de ar: comprimento e largura
BAIXO = Matrix.Rotation(math.radians(180), 4, "X")


def canto(recuo, seg=14):
    """Pontos (y, z) da curva, da parede até a aba, afastados `recuo` para dentro do carro."""
    r = R - recuo
    pontos = [(Y - R + r * math.cos(math.pi / 2 * i / seg), r * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    return pontos + [(ABA, R - recuo)]


def faixa(dentro, fora):
    return canto(dentro) + canto(fora)[::-1]


def gerar(saida):
    t = Malha("teto")
    ferro, inox = "ferro_pintado", "inox_escovado"
    mx, my = DUTO[0] / 2 - 0.012, DUTO[1] / 2 - 0.012
    # Forro plano em quatro chapas, com o vão do ar no meio.
    for a, b in (((-X, -ABA + 0.002), (X, -my)), ((-X, my), (X, ABA - 0.002)), ((-X, -my), (-mx, my)), ((mx, -my), (X, my))):
        estado = t.sorte.getstate()
        t.caixa((a[0], a[1], R), (b[0], b[1], R + GROSSO), ferro, 0,
                cortes=((0, -X + JUNTA + 0.03), (0, X - JUNTA - 0.03), (0, -mx - 0.05), (0, mx + 0.05), (1, -my - 0.05), (1, my + 0.05), (1, ABA - 0.05), (1, -ABA + 0.05)))
        t.sorte.setstate(estado)
    t.caixa((-mx, -my, R + 0.022), (mx, my, R + GROSSO), ferro)  # fundo do duto

    alto = [(Y + 0.004, 0.002), (Y - 0.0002, 0), (Y - 0.010, 0), (Y - 0.012, 0.004), (Y - 0.012, 0.014), (Y - 0.008, 0.020), (Y + 0.004, 0.022)]
    if LONGE:  # sem o chanfro de baixo, que virava uma linha tracejada
        alto = [(Y + 0.004, 0), (Y - 0.012, 0), (Y - 0.012, 0.017), (Y + 0.004, 0.022)]
    for lado in (1, -1):
        vira = lambda pts: [(lado * y, z) for y, z in pts]
        t.perfil(vira(faixa(0, -GROSSO)), -X, X, ferro, divisoes=12)
        # Friso que cobre a emenda entre o canto e o forro, e o que encosta no alto da parede.
        y = lado * ABA
        t.perfil([(y - 0.013, R + 0.002), (y - 0.013, R - 0.002), (y - 0.008, R - 0.006), (y + 0.008, R - 0.006), (y + 0.013, R - 0.002), (y + 0.013, R + 0.002)],
                 -X, X, inox, divisoes=2)
        t.perfil(vira(alto), -X, X, inox, divisoes=2)
        for x in (-0.40, 0.0, 0.40):
            t.parafuso(em(x, y, R - 0.006, BAIXO))
        # Mata-junta em curva: continua a da parede e esconde o encontro dos módulos.
        t.perfil(vira(faixa(0.0035, -0.002)), -X - JUNTA / 2, -X + JUNTA / 2, inox)
        for i in (3, 8, 12):
            g = math.radians(90 * i / 14)
            y1, z1 = Y - R + (R - 0.0035) * math.cos(g), (R - 0.0035) * math.sin(g)
            giro = Vector((0, -lado * math.cos(g), -math.sin(g))).to_track_quat("Z", "X").to_matrix().to_4x4()  # para o centro da curva
            t.rebite(em(-X, lado * y1, z1, giro))
    t.caixa((-X - JUNTA / 2, -ABA, R - 0.0035), (-X + JUNTA / 2, ABA, R + 0.002), inox, C, veio=1)
    for i in range(12):
        y = -0.96 + 1.92 * i / 11
        t.rebite(em(-X, y, R - 0.0035, BAIXO))

    # Saída de ar: moldura aparafusada e aletas inclinadas, que jogam o ar para os lados.
    t.pilha(retangulo(DUTO[0], DUTO[1], 0.012, seg=4), [(0, -0.002), (0, 0.003), (C, 0.0045), (0.0150, 0.0060), (0.0170, 0.0050), (0.0170, -0.002)],
            inox, anel=True, matriz=em(0, 0, R, BAIXO), desgaste=lambda p: 0.15)
    for x in (-DUTO[0] / 2 + 0.008, 0, DUTO[0] / 2 - 0.008):
        for y in (-DUTO[1] / 2 + 0.0082, DUTO[1] / 2 - 0.0082):
            t.parafuso(em(x, y, R - 0.0052, BAIXO))
    n = 8
    for i in range(n):
        y = -my + 2 * my * (i + 0.5) / n
        giro = Matrix.Rotation(math.radians(-42 if y > 0 else 42), 4, "X")
        t.caixa((-mx - 0.002, -0.0095, -0.0006), (mx + 0.002, 0.0095, 0.0006), inox, 0.0004, veio=0, matriz=em(0, y, R + 0.008, giro))
    for x in (-mx / 3, mx / 3):
        t.caixa((x - 0.002, -my, R + 0.012), (x + 0.002, my, R + 0.016), inox, 0.0005)
    exportar(saida, [t], (MODULO + JUNTA / 2, 2 * (Y + GROSSO), R + GROSSO))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
