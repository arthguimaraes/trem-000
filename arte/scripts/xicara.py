"""Xícara de café da companhia: louça grossa de ferrovia, friso e nome em verde. Origem no pé, no meio."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Vector

from kit import FRENTE, Malha, circulo, em, exportar, perto

RAIO, ALTURA = 0.0420, 0.0620
FORA = [(0.0195, 0.0022), (0.0222, 0.0018), (0.0230, 0.0003), (0.0240, 0.0), (0.0250, 0.0006), (0.0254, 0.0030), (0.0272, 0.0052), (0.0318, 0.0098),
        (0.0358, 0.0168), (0.0384, 0.0260), (0.0397, 0.0360), (0.0405, 0.0450), (0.04075, 0.04850), (0.04076, 0.04858), (0.04082, 0.04938), (0.04083, 0.04946),
        (0.04108, 0.05200), (0.04109, 0.05208), (0.04138, 0.05540), (0.04139, 0.05548), (0.0419, 0.0600), (0.0420, 0.0608)]
DENTRO = [(0.0417, 0.0616), (0.0409, 0.0620), (0.0399, 0.0617), (0.0391, 0.0605), (0.0378, 0.0480), (0.0366, 0.0340), (0.0345, 0.0220), (0.0305, 0.0135),
          (0.0240, 0.0090), (0.0150, 0.0074), (0.0060, 0.0070)]


def raio_em(z):
    for (r0, z0), (r1, z1) in zip(FORA[4:], FORA[5:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return RAIO


def friso(p):
    """Uma faixa larga e uma fina, só do lado de fora."""
    z = math.floor(p.z * 1e5 + 0.5) / 1e5
    return 1.0 if (0.0520 < z < 0.0555 and p.xy.length > 0.0405) or (0.0485 < z < 0.04945 and p.xy.length > 0.0400) else 0.0


def suave(pontos, n=3):
    """Mais pontos entre os dados, por Catmull-Rom."""
    p = [Vector(q) for q in [pontos[0], *pontos, pontos[-1]]]
    saida = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        saida += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in (i / n for i in range(n))]
    return saida + [p[-1]]


def malha(lados=60, curvas=2):
    """Os cacos usam menos lados e letra mais simples: juntos, têm o dobro de faces."""
    x = Malha("xicara")
    # A colher risca o fundo, e a boca perde o brilho onde se bebe, do lado oposto ao da mão direita.
    uso = lambda p: max(0.42 * perto(p, (0, 0, 0.007), (0.032, 0.032, 0.012)), 0.38 * perto(p, (-0.03, -0.03, 0.062), (0.03, 0.03, 0.008)), 0.5 if p.z < 0.0005 else 0)
    x.pilha(circulo(RAIO, lados), [(RAIO - r, z) for r, z in FORA + DENTRO], "esmalte", desgaste=uso, tinta=friso)
    # Asa: cabe um dedo, e as pontas entram na parede da xícara.
    caminho = [(0.0385, 0.0500), (0.0430, 0.0508), (0.0500, 0.0512), (0.0570, 0.0496), (0.0622, 0.0452), (0.0640, 0.0390), (0.0626, 0.0322), (0.0580, 0.0262),
               (0.0510, 0.0215), (0.0440, 0.0192), (0.0385, 0.0190), (0.0350, 0.0200)]
    grossura = [1.45, 1.22, 1.03, 1, 1, 1, 1, 1, 1.05, 1.18, 1.35, 1.45]
    asa = suave([(a, g, z) for (a, z), g in zip(caminho, grossura)])  # a grossura viaja no lugar do Y
    x.tubo([(q.x, 0, q.z) for q in asa], [(0.0029 * q.y, 0.0046 * q.y, 2.4) for q in asa], "esmalte", lados=12 if curvas > 1 else 10, cima=(0, 1, 0), desgaste=lambda p: 0.12)

    def dobra(p, meio):
        z = meio + p.y
        r = raio_em(z) + p.z
        a = p.x / RAIO
        return Vector((r * math.sin(a), -r * math.cos(a), z))
    for linha, altura, meio in (("GRAY COAST", 0.0074, 0.0372), ("RAILWAY", 0.0050, 0.0286)):
        x.texto(linha, altura, "esmalte", em(0, 0, 0), relevo=0.00020, forma=lambda p, m=meio: dobra(p, m), curvas=curvas, cortes=1)
    return x


def gerar(saida):
    exportar(saida, [malha()], (RAIO + 0.0669, 2 * RAIO, ALTURA))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
