"""Roda, sem abrir o Blender, cada script de arte/scripts/ e grava o .glb em jogo/modelos/.

As peças de PECAS_LONGE, em arte/padroes.py, saem duas vezes: inteiras e no nível de detalhe, em <peça>_longe.glb.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from programas import BLENDER, JOGO, RAIZ, rodar

sys.path.insert(0, str(RAIZ / "arte"))
import padroes  # noqa: E402

MODELOS = JOGO / "modelos"


def gerar(pasta):
    """Devolve a lista de falhas."""
    def um(tarefa):
        script, longe = tarefa
        saida = Path(pasta) / f"{script.stem}{'_longe' if longe else ''}.glb"
        certo, texto = rodar(BLENDER, "--background", "--factory-startup", "--python-exit-code", "1",
                             "--python", script, "--", saida, *longe)
        return "" if certo and saida.exists() else f"{script.name}: o Blender falhou\n{texto}"

    scripts = sorted((RAIZ / "arte" / "scripts").glob("*.py"))
    tarefas = [(s, []) for s in scripts] + [(s, [f"longe={padroes.LONGE}"]) for s in scripts if s.stem in padroes.PECAS_LONGE]
    with ThreadPoolExecutor(4) as grupo:
        return [falha for falha in grupo.map(um, tarefas) if falha]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    falhas = gerar(MODELOS)
    print("\n".join(falhas) or f"Modelos gravados em {MODELOS}")
    sys.exit(bool(falhas))
