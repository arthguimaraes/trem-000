"""Parafuso de fenda único do trem, solto e com a haste. Nas peças montadas entra só a cabeça, feita pelo kit.
Origem na face onde ele aperta; a cabeça aponta para +Z."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import Malha, circulo, em, exportar

RAIO, HASTE, COMPRIDO, PASSO = 0.0042, 0.0021, 0.025, 0.0010


def gerar(saida):
    p = Malha("parafuso")
    p.parafuso(em(0, 0, 0), 0.4, seg=40, raio=RAIO, solto=True)
    # Cone que assenta no rebaixo da chapa.
    p.pilha(circulo(RAIO, 40), [(0, -0.00042), (0.0001, -0.0007), (RAIO - HASTE, -0.0026), (RAIO - HASTE + 0.0002, -0.0030)],
            "inox_escovado", desgaste=lambda v: 0.2)
    # Rosca: hélice de verdade, em volta de um núcleo liso.
    nucleo = HASTE - 0.0006
    p.pilha(circulo(nucleo, 24), [(0.0006, -COMPRIDO), (0, -COMPRIDO + 0.0008), (0, -0.0028)], "inox_escovado")
    lados, fundo, topo = 20, -COMPRIDO + 0.0012, -0.0040
    voltas = (topo - fundo) / PASSO
    n = int(voltas * lados)
    caminho, secoes = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / lados
        some = min(1, i / lados, (n - i) / lados)  # a rosca nasce e morre em uma volta
        r = nucleo + 0.0006 * some - 0.0003
        caminho.append((r * math.cos(a), r * math.sin(a), fundo + PASSO * i / lados))
        secoes.append((0.00032, 0.00042, 1.3))
    p.tubo(caminho, secoes, "inox_escovado", lados=4, desgaste=lambda v: 0.3)
    exportar(saida, [p], (2 * RAIO, 2 * RAIO, COMPRIDO + RAIO * 0.36))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
