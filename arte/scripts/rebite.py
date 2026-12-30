"""Rebite único do trem, solto e já batido. Nas peças montadas entra só a cabeça, feita pelo kit.
Origem na face da chapa; a cabeça aponta para +Z."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import Malha, circulo, exportar

RAIO, HASTE, CHAPAS = 0.0040, 0.0020, 0.0040


def gerar(saida):
    r = Malha("rebite")
    folga = RAIO - HASTE
    # De baixo para cima: cabeça esmagada pelo martelo, haste e cabeça redonda.
    r.pilha(circulo(RAIO, 40),
            [(0.0020, -CHAPAS - 0.0014), (0.0011, -CHAPAS - 0.0013), (0.0008, -CHAPAS - 0.0009), (0.0009, -CHAPAS - 0.0002), (0.0012, -CHAPAS),
             (folga, -CHAPAS), (folga, 0), (0.0001, 0), (0, 0.0002), (0.00016, 0.0009), (0.0006, 0.0016), (0.0014, 0.0022), (0.0024, 0.00245), (0.0034, 0.0025)],
            "inox_escovado", desgaste=lambda p: 0.5 if p.z < -CHAPAS else 0.2, espelho=True)
    exportar(saida, [r], (2 * RAIO, 2 * RAIO, CHAPAS + 0.0039))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
