"""Cacos da xícara: poucos pedaços grandes, alguns pequenos e a asa partida. Mesma origem da peça inteira."""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent), str(Path(__file__).resolve().parent)]
import xicara
from kit import exportar, quebrar

SEMENTES = [(0.000, 0.000, 0.004), (-0.034, -0.020, 0.040), (0.004, -0.040, 0.044), (0.036, -0.016, 0.052), (0.030, 0.026, 0.034),
            (-0.010, 0.040, 0.038), (-0.036, 0.016, 0.056), (0.064, 0.000, 0.046), (0.060, 0.000, 0.026), (-0.026, -0.012, 0.016)]


def gerar(saida):
    exportar(saida, quebrar(xicara.malha(lados=52, curvas=1), SEMENTES), (xicara.RAIO + 0.0669, 2 * xicara.RAIO, xicara.ALTURA), separadas=True)


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
