"""Placa esmaltada da companhia, presa por quatro parafusos. Origem no meio, na face da parede. As letras olham para -Y."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Vector, noise

from kit import FRENTE, Malha, circulo, em, exportar, perto, retangulo

LARGURA, ALTURA, FACE = 0.360, 0.180, 0.0030
FUROS = [(sx * (LARGURA / 2 - 0.0160), sz * (ALTURA / 2 - 0.0160)) for sx in (-1, 1) for sz in (-1, 1)]
# Texto, altura da letra e altura na placa.
LINHAS = (("PROIBIDO PERMANECER", 0.0300, 0.0420), ("NA PLATAFORMA", 0.0300, 0.0040), ("COM O TREM EM MOVIMENTO", 0.0165, -0.0290),
          ("COMPANHIA FÉRREA MERIDIONAL", 0.0100, -0.0575))


def gerar(saida):
    p = Malha("placa")

    def lascas(v):
        borda = min(LARGURA / 2 - abs(v.x), ALTURA / 2 - abs(v.z))
        perda = 0.62 + 0.55 * noise.noise(Vector((v.x * 24, 0, v.z * 24)) + Vector((7.3, 0, 1.9)))
        mala = 0.5 * perto(v, (LARGURA / 2, v.y, -ALTURA / 2), (0.05, 1, 0.04))  # a bagagem bate neste canto
        return (perda + mala) * max(0, 1 - borda / 0.009)
    p.pilha(retangulo(LARGURA, ALTURA, 0.014, seg=5, lados=(18, 9)),
            [(0.0012, 0), (0, 0.0008), (0, 0.0016), (0.0012, 0.0028), (0.0036, 0.0033), (0.0070, 0.0033), (0.0110, FACE), (0.0270, FACE), (0.0340, FACE)],
            "esmalte", matriz=em(0, 0, 0, FRENTE), desgaste=lascas)
    p.pilha(retangulo(LARGURA - 0.060, ALTURA - 0.024, 0.004, seg=2), [(0, FACE - 0.001), (0, FACE + 0.0003), (0.0020, FACE + 0.0003), (0.0020, FACE - 0.001)],
            "esmalte", anel=True, matriz=em(0, 0, 0, FRENTE), tinta=lambda v: 1.0)
    for texto, letra, z in LINHAS:
        p.texto(texto, letra, "esmalte", em(0, -FACE, z, FRENTE), largura=LARGURA - 0.084, curvas=1 if letra < 0.012 else 2, colada=True)
    for i, (x, z) in enumerate(FUROS):
        # O aperto do parafuso trincou o esmalte em volta do furo.
        p.pilha(circulo(0.0085, 16), [(0, FACE - 0.001), (0.0004, FACE + 0.0004), (0.0018, FACE + 0.0008), (0.0032, FACE + 0.0008)], "esmalte",
                matriz=em(x, 0, z, FRENTE), desgaste=lambda v, k=i: 0.80 + 0.5 * noise.noise(v * 160 + Vector((k, 0, 0))))
        p.parafuso(em(x, -FACE - 0.0010, z, FRENTE), seg=16)
    exportar(saida, [p], (LARGURA, 0.0055, ALTURA))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
