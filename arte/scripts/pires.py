"""Pires da xícara da companhia. Origem no pé, no meio. A xícara assenta no rebaixo, 6,2 mm acima do apoio."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import Malha, circulo, exportar, perto

RAIO, ALTURA, ASSENTO = 0.0750, 0.0185, 0.0062
PERFIL = [(0.0360, 0.0024), (0.0385, 0.0018), (0.0395, 0.0002), (0.0405, 0.0), (0.0415, 0.0006), (0.0425, 0.0026), (0.0520, 0.0062), (0.0640, 0.0112), (0.0735, 0.0160),
          (0.0748, 0.0170), (0.0750, 0.0178), (0.0746, 0.0184), (0.0736, 0.0185), (0.0722, 0.0182),
          (0.07170, 0.01800), (0.07165, 0.01798), (0.06850, 0.01660), (0.06845, 0.01658), (0.06700, 0.01590), (0.06695, 0.01588), (0.06620, 0.01555), (0.06615, 0.01553),
          (0.0560, 0.0116), (0.0440, 0.0082), (0.0330, 0.0072), (0.0285, 0.0074), (0.0268, 0.0070), (0.0260, 0.0062), (0.0140, 0.0062), (0.0050, 0.0062)]


def friso(v):
    raio = round(v.xy.length, 5)
    return 1.0 if v.z > 0.0140 and (0.06847 < raio < 0.07168 or 0.06617 < raio < 0.06698) else 0.0


def malha():
    p = Malha("pires")
    # A xícara roda no rebaixo e deixa um anel fosco.
    uso = lambda v: max(0.45 * math.exp(-((v.xy.length - 0.0240) / 0.005) ** 2) if v.z > 0.005 else 0, 0.5 if v.z < 0.0004 else 0,
                        0.35 * perto(v, (0.05, -0.05, 0.018), 0.03))
    p.pilha(circulo(RAIO, 72), [(RAIO - r, z) for r, z in PERFIL], "esmalte", desgaste=uso, tinta=friso)
    return p


def gerar(saida):
    exportar(saida, [malha()], (2 * RAIO, 2 * RAIO, ALTURA))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
