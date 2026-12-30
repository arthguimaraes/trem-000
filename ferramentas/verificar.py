"""Roda todas as verificações do projeto. Termina com código 1 se alguma falhar.

Com --hook, atende ao evento Stop do Claude Code: código 2 devolve o trabalho a ele.
"""
import json
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from gerar_modelos import MODELOS, gerar
from programas import GODOT, JOGO, RAIZ, rodar

VERSAO_GODOT = "4.8.stable"


def textos():
    certo, saida = rodar(sys.executable, RAIZ / "ferramentas" / "verificar_textos.py")
    return "" if certo else saida


def modelos():
    # shortcut: refaz todos os modelos a cada vez, trocar por só os alterados quando o hook passar de 30 s
    with tempfile.TemporaryDirectory() as pasta:
        falhas = gerar(pasta)
        feitos = {p.name: p.read_bytes() for p in Path(pasta).glob("*.glb")}
    for nome, conteudo in feitos.items():
        salvo = MODELOS / nome
        if not salvo.exists() or salvo.read_bytes() != conteudo:
            falhas.append(f"{nome} difere do que o script gera. Rode ferramentas/gerar_modelos.py")
    return "\n".join(falhas)


def godot():
    certo, versao = rodar(GODOT, "--version")
    if not certo or not versao.startswith(VERSAO_GODOT):
        return f"O projeto usa a Godot {VERSAO_GODOT}. Resposta: {versao}"
    for argumentos in (["--import"], ["--script", "res://ferramentas/verificar.gd"]):
        certo, saida = rodar(GODOT, "--headless", "--path", JOGO, *argumentos)
        if not certo:
            return saida
    return ""


def cronometrar(teste):
    inicio = time.perf_counter()
    return teste.__name__, teste(), time.perf_counter() - inicio


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    # As três não dependem uma da outra: rodam juntas para o hook não atrasar o trabalho.
    with ThreadPoolExecutor() as grupo:
        resultados = list(grupo.map(cronometrar, (textos, modelos, godot)))
    falhou = any(erro for _, erro, _ in resultados)
    relatorio = "\n".join(f"{'FALHOU' if erro else 'ok    '} {nome} ({segundos:.1f} s)" + (f"\n{erro}" if erro else "")
                          for nome, erro, segundos in resultados)

    if "--hook" not in sys.argv:
        print(relatorio)
        return int(falhou)
    if not falhou:
        return 0
    if json.load(sys.stdin.buffer).get("stop_hook_active"):
        # Já devolveu uma vez. Deixa parar e avisa o Arthur, para não girar para sempre.
        print(json.dumps({"systemMessage": "A verificação continua falhando:\n" + relatorio}))
        return 0
    print("A verificação falhou. Corrija antes de encerrar.\n" + relatorio, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
