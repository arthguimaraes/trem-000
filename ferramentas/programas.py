"""Onde estão a Godot e o Blender, e como rodá-los."""
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
JOGO = RAIZ / "jogo"
GODOT = "godot"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def rodar(*comando, limite=300):
    """Roda um programa e devolve (deu_certo, saída). A Godot às vezes erra e sai com código 0."""
    try:
        feito = subprocess.run([str(c) for c in comando], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace", timeout=limite)
    except (OSError, subprocess.TimeoutExpired) as erro:
        return False, str(erro)
    com_erro = re.search(r"^\s*(\w+ )?ERROR:", feito.stdout, re.M)
    return feito.returncode == 0 and not com_erro, feito.stdout.strip()
