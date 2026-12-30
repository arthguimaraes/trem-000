"""Roda, sem abrir o Blender, cada script de arte/scripts/ e grava o .glb em jogo/modelos/."""
import sys
from pathlib import Path

from programas import BLENDER, JOGO, RAIZ, rodar

MODELOS = JOGO / "modelos"


def gerar(pasta):
    """Devolve a lista de falhas."""
    falhas = []
    for script in sorted((RAIZ / "arte" / "scripts").glob("*.py")):
        saida = Path(pasta) / f"{script.stem}.glb"
        certo, texto = rodar(BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                             "--python", script, "--", saida)
        if not certo or not saida.exists():
            falhas.append(f"{script.name}: o Blender falhou\n{texto}")
    return falhas


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    falhas = gerar(MODELOS)
    print("\n".join(falhas) or f"Modelos gravados em {MODELOS}")
    sys.exit(bool(falhas))
