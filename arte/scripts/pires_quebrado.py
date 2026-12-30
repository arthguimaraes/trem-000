"""Cacos do pires. Mesma origem da peça inteira."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import pires
from kit import exportar, quebrar

SEMENTES = [(-0.040, -0.030, 0.010), (0.030, -0.045, 0.012), (0.052, 0.018, 0.012), (0.004, 0.012, 0.005), (-0.012, 0.056, 0.014), (-0.058, 0.026, 0.014), (0.066, -0.014, 0.016),
            (0.054, -0.046, 0.016), (0.040, 0.054, 0.016), (-0.016, -0.004, 0.006)]


def gerar(saida):
    exportar(saida, quebrar(pires.malha(), SEMENTES), (2 * pires.RAIO, 2 * pires.RAIO, pires.ALTURA), separadas=True)


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
