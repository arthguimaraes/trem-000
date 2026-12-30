"""Abre o jogo em uma janela, grava uma captura de tela e fecha.

Uso: capturar.py [saida.png] [res://cena.tscn]
"""
import shutil
import sys
import tempfile
from pathlib import Path

from programas import GODOT, JOGO, RAIZ, rodar

QUADROS = 30  # tempo para sombras e névoa se estabilizarem


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    saida = Path(sys.argv[1] if len(sys.argv) > 1 else RAIZ / "capturas" / "tmp" / "captura.png").resolve()
    cena = sys.argv[2:3]
    certo, texto = rodar(GODOT, "--headless", "--path", JOGO, "--import")
    if certo:
        with tempfile.TemporaryDirectory() as pasta:
            certo, texto = rodar(GODOT, "--path", JOGO, *cena, "--write-movie", Path(pasta) / "q.png",
                                 "--quit-after", QUADROS)
            quadros = sorted(Path(pasta).glob("*.png"))
            if certo and quadros:
                saida.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(quadros[-1], saida)
                print(f"{texto}\nCaptura gravada em {saida}")
                return 0
    print(f"A captura falhou.\n{texto}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
