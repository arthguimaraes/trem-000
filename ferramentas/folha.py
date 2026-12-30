"""Grava a folha de contato de cada modelo em capturas/etapa1/. Uso: folha.py modelo [modelo...]"""
import sys
from concurrent.futures import ThreadPoolExecutor

from programas import GODOT, JOGO, RAIZ, rodar


def folha(nome):
    saida = RAIZ / "capturas" / "etapa1" / f"{nome}.png"
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.unlink(missing_ok=True)
    certo, texto = rodar(GODOT, "--path", JOGO, "--script", "res://ferramentas/folha.gd", "--", saida, nome)
    certo = certo and saida.exists()
    print(f"Folha gravada em {saida}" if certo else f"{nome}: a folha falhou.\n{texto}")
    return certo


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    certo, texto = rodar(GODOT, "--headless", "--path", JOGO, "--import")
    if not certo:
        print(f"A importação falhou.\n{texto}")
        return 1
    with ThreadPoolExecutor(3) as grupo:
        return 0 if all(list(grupo.map(folha, sys.argv[1:]))) else 1


if __name__ == "__main__":
    sys.exit(main())
