"""Compara os métodos de antisserrilhado da seção 7.10 e grava as ampliações em capturas/etapa2/.

Uso: uv run --no-project --with numpy --with pillow python ferramentas/serrilhado.py

"ref" é a mesma imagem com o dobro da resolução e MSAA 8x, reduzida. Os números, no claro-escuro de 0 a 255:
  erro     distância média até a ref: menor é melhor
  cintila  quanto essa distância muda de um quadro para o outro: menor é melhor
  pisca    parte dos pontos em que a mudança passa de 16
  nitidez  contraste entre pontos vizinhos, em relação à ref: abaixo de 1, borra; acima, serrilha
"""
import math
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from programas import GODOT, JOGO, RAIZ, rodar

SAIDA = RAIZ / "capturas" / "etapa2"
FONTE = JOGO / "fontes" / "BarlowCondensed-SemiBold.ttf"
LARGURA, ALTURA, ABERTURA = 1920, 1080, 70
MOVIMENTOS = {"parada": range(0, 30, 6), "andando": range(30), "balanco": range(30)}
METODOS = {"sem": "sem", "msaa4_smaa": "MSAA 4x com SMAA", "msaa8": "MSAA 8x", "msaa8_smaa": "MSAA 8x com SMAA", "taa": "TAA", "ref": "referência"}
OLHO, GIRO = (-1.75, 1.65, 0.35), (-8, -76)  # a câmera de prova_encaixe.tscn
# Pontos do carro que mostram cada causa da tabela 7.10.
PONTOS = {"friso do teto": (0.63, 2.33, -0.2), "placa": (1.83, 1.5, -0.75), "porta e batente": (1.82, 1.93, -0.30), "dobradiça": (1.82, 0.98, -0.34),
          "janela": (0.44, 1.05, -1.42), "luminária": (0.10, 1.90, 1.36), "pé da poltrona": (-0.10, 0.02, -0.68), "piso": (1.2, 0, 0.1)}


def quadro(pasta, movimento, metodo, i):
    return np.fromfile(pasta / f"{movimento}_{metodo}_{i:02d}.rgb", np.uint8).reshape(ALTURA, LARGURA, 3)


def na_tela(ponto, andou):
    x, y, z = ponto[0] - OLHO[0] - andou, ponto[1] - OLHO[1], ponto[2] - OLHO[2]
    a, b = (math.radians(g) for g in GIRO)
    x, z = x * math.cos(b) - z * math.sin(b), x * math.sin(b) + z * math.cos(b)
    y, z = y * math.cos(a) + z * math.sin(a), -y * math.sin(a) + z * math.cos(a)
    k = ALTURA / 2 / math.tan(math.radians(ABERTURA / 2)) / -z
    return LARGURA / 2 + x * k, ALTURA / 2 - y * k


def ampliar(pasta, movimento, i, pontos, metodos, largura=120, altura=80):
    """Uma linha por ponto e uma coluna por método, a 300%, sem suavizar."""
    passo_x, passo_y = largura * 3 + 6, altura * 3 + 30
    folha = Image.new("RGB", (passo_x * len(metodos), passo_y * len(pontos)), (40, 40, 40))
    lapis, fonte = ImageDraw.Draw(folha), ImageFont.truetype(str(FONTE), 22)
    for c, metodo in enumerate(metodos):
        imagem = Image.fromarray(quadro(pasta, movimento, metodo, i))
        for l, nome in enumerate(pontos):
            x, y = na_tela(PONTOS[nome], i / 60 if movimento == "andando" else 0)
            x, y = (round(min(max(v - lado / 2, 0), total - lado)) for v, lado, total in ((x, largura, LARGURA), (y, altura, ALTURA)))
            folha.paste(imagem.crop((x, y, x + largura, y + altura)).resize((largura * 3, altura * 3), Image.NEAREST), (c * passo_x, l * passo_y + 27))
            lapis.text((c * passo_x + 4, l * passo_y), f"{METODOS[metodo]}: {nome}", font=fonte, fill="white")
    return folha


def medir(pasta, movimento, quadros):
    def cinza(metodo):
        return [quadro(pasta, movimento, metodo, i) @ np.array([.299, .587, .114], np.float32) for i in quadros]

    def contraste(imagens):
        return np.mean([np.abs(np.diff(im, axis=1)).mean() for im in imagens])

    ref, linhas = cinza("ref"), []
    for metodo in METODOS:
        if metodo != "ref":
            imagens = cinza(metodo)
            erros = [a - b for a, b in zip(imagens, ref)]
            mudou = [np.abs(b - a) for a, b in zip(erros, erros[1:])]
            linhas.append(f"{movimento:8} {METODOS[metodo]:18} erro {np.mean([np.sqrt((e ** 2).mean()) for e in erros]):.2f} | cintila {np.mean([m.mean() for m in mudou]):.2f}"
                  f" | pisca {100 * np.mean([(m > 16).mean() for m in mudou]):.2f}% | nitidez {contraste(imagens) / contraste(ref):.2f}")
    return "\n".join(linhas)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory() as nome, ThreadPoolExecutor(3) as grupo:
        pasta, contas = Path(nome), []
        for movimento, quadros in MOVIMENTOS.items():
            certo, texto = rodar(GODOT, "--path", JOGO, "--fixed-fps", "60", "--script", "res://ferramentas/serrilhado.gd", "--", pasta, movimento, limite=60)
            if not certo:
                print(f"{movimento}: a captura falhou.\n{texto}")
                return 1
            contas.append(grupo.submit(medir, pasta, movimento, quadros))  # mede enquanto a próxima é desenhada
        print("\n".join(conta.result() for conta in contas))
        (SAIDA / "serrilhado_andando").mkdir(parents=True, exist_ok=True)
        for movimento, i in (("parada", 0), ("andando", 14), ("balanco", 14)):
            ampliar(pasta, movimento, i, PONTOS, METODOS).save(SAIDA / f"serrilhado_{movimento}_300.png")
        for n in range(10):
            ampliar(pasta, "andando", n * 3, ["placa", "porta e batente", "friso do teto"], ["msaa4_smaa", "msaa8", "taa", "ref"]).save(SAIDA / "serrilhado_andando" / f"{n + 1:02d}.png")
        Image.fromarray(quadro(pasta, "parada", "msaa8", 0)).save(SAIDA / "encaixe_msaa8.png")
    print(f"Ampliações gravadas em {SAIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
