"""Gera em jogo/sons/ os sons de louça, por soma de modos de vibração. Nenhuma gravação de terceiros."""
import array
import math
import random
import wave

from programas import JOGO

TAXA = 44100
MODOS = ((1.0, 1.0, 26), (1.83, 0.7, 34), (2.71, 0.5, 48), (3.94, 0.35, 70), (5.2, 0.2, 95))  # frequência relativa, força e queda


def gravar(nome, amostras):
    pico = max(abs(a) for a in amostras)
    with wave.open(str(JOGO / "sons" / f"{nome}.wav"), "wb") as arquivo:
        arquivo.setparams((1, 2, TAXA, 0, "NONE", ""))
        arquivo.writeframes(array.array("h", (int(29000 * a / pico) for a in amostras)).tobytes())


def tinir(saida, inicio, base, forca, sorte, queda=1.0):
    for relativa, peso, cai in MODOS:
        f, fase = base * relativa * sorte.uniform(0.985, 1.015), sorte.uniform(0, math.tau)
        if f > TAXA * 0.45:
            continue
        for i in range(int(inicio * TAXA), len(saida)):
            t = i / TAXA - inicio
            if t * cai * queda > 7:
                break
            saida[i] += forca * peso * math.exp(-t * cai * queda) * math.sin(math.tau * f * t + fase) * min(1, t * 4000)


def main():
    (JOGO / "sons").mkdir(exist_ok=True)
    for n in range(1, 5):
        sorte = random.Random(n)
        toque = [0.0] * int(0.30 * TAXA)
        tinir(toque, 0, sorte.uniform(2300, 2900), 1.0, sorte)
        gravar(f"louca_toque_{n}", toque)
        quebra = [0.0] * int(0.9 * TAXA)
        for i in range(int(0.05 * TAXA)):  # estalo seco da parede que cede
            quebra[i] += sorte.uniform(-1, 1) * 2.2 * math.exp(-i / TAXA * 90)
        for _ in range(16):  # cacos que se separam e tocam o chão
            quando = sorte.expovariate(6)
            if quando < 0.7:
                tinir(quebra, quando, sorte.uniform(2600, 6200), sorte.uniform(0.2, 0.9) * math.exp(-quando * 2.5), sorte, 1.6)
        gravar(f"louca_quebra_{n}", quebra)


if __name__ == "__main__":
    main()
