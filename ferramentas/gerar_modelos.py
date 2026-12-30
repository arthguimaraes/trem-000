"""Roda, sem abrir o Blender, cada script de arte/scripts/ e grava o .glb em jogo/modelos/."""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from programas import BLENDER, JOGO, RAIZ, rodar

MODELOS = JOGO / "modelos"


def gerar(pasta):
    """Devolve a lista de falhas."""
    def um(script):
        saida = Path(pasta) / f"{script.stem}.glb"
        certo, texto = rodar(BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                             "--python", script, "--", saida)
        return "" if certo and saida.exists() else f"{script.name}: o Blender falhou\n{texto}"

    with ThreadPoolExecutor(4) as grupo:
        return [falha for falha in grupo.map(um, sorted((RAIZ / "arte" / "scripts").glob("*.py"))) if falha]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    falhas = gerar(MODELOS)
    print("\n".join(falhas) or f"Modelos gravados em {MODELOS}")
    sys.exit(bool(falhas))
