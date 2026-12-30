"""Prova dos pontos claros que corriam pelas bordas (seção 7.10): 30 quadros da câmera andando devagar, a 300%.

Uso: uv run --no-project --with numpy --with pillow python ferramentas/pontos.py PROJETO_ANTES

PROJETO_ANTES é a pasta `jogo` de uma versão anterior, já importada e com ferramentas/pontos.gd. Grava em capturas/etapa2/:
  pontos_antes_depois/01..30.png  quatorze lugares, antes à esquerda e depois à direita
  pontos_antes_depois.png         os quatro lugares principais em movimento (PNG animado, abre no navegador)
  pontos_metodos_300.png          os mesmos lugares em cada método de antisserrilhado, antes da correção
Imprime quantos pontos isolados há por recorte: pixels mais claros, ou mais escuros, que os vizinhos em todas as direções.
"""
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from programas import GODOT, JOGO, RAIZ, rodar
from serrilhado import FONTE, METODOS

SAIDA = RAIZ / "capturas" / "etapa2"
LARGURA, ALTURA, QUADROS, ZOOM = 120, 80, 30, 3
LIMITE = 14  # de 0 a 255: abaixo disto, o ponto se perde na textura
PRINCIPAIS = ["moldura e peitoril", "friso da parede", "peitoril a 1 m", "grelha no reflexo"]


def isolados(imagem):
    return claros(imagem) + claros(255 - imagem.astype(np.float32))


def claros(imagem):
    """Conta os pontos claros soltos. Em uma linha contínua, a luz somada na largura dela é a mesma de um passo para o outro;
    em uma pontilhada, cai dos dois lados de cada ponto. Procura isso em oito direções, a até 4 pixels."""
    c = np.pad(imagem @ np.array([.299, .587, .114], np.float32), 5, mode="edge")
    menor = None
    for dx, dy, passos in ((1, 0, (1, 2, 3)), (0, 1, (1, 2, 3)), (1, 1, (1, 2, 3)), (1, -1, (1, 2, 3)), (2, 1, (1, 2)), (2, -1, (1, 2)), (1, 2, (1, 2)), (1, -2, (1, 2))):
        eixo = 1 if abs(dy) > abs(dx) else 0
        soma = sum(np.roll(c, d, eixo) for d in (-2, -1, 0, 1, 2))
        lados = [np.maximum(np.roll(soma, (dy * k, dx * k), (0, 1)), np.roll(soma, (-dy * k, -dx * k), (0, 1))) for k in passos]
        salto = soma - np.minimum.reduce(lados)
        menor = salto if menor is None else np.minimum(menor, salto)
    topo = c >= np.maximum.reduce([np.roll(c, d, e) for d in (-1, 1) for e in (0, 1)])
    return int((topo & (menor > LIMITE))[5:-5, 5:-5].sum())


def conferir():
    """Uma linha contínua não conta, em qualquer inclinação ou espessura; a mesma linha tracejada, sim."""
    y, x = np.mgrid[:ALTURA * 8, :LARGURA * 8] / 8
    def cor(v):
        v = v.reshape(ALTURA, 8, LARGURA, 8).mean((1, 3))
        return np.repeat(200 * v[..., None], 3, 2).astype(np.float32)
    for inclina in (0, 0.1, 0.2, 0.35, 0.5, 0.63):
        for largo in (0.4, 1, 2):
            linha = (abs(y - 4 - x * inclina) < largo / 2 * (1 + inclina ** 2) ** 0.5).astype(np.float32)
            meio, tracejada = isolados(cor(linha)), isolados(cor(linha * (x % 5 < 2)))
            assert meio <= 2 and tracejada >= 15, (inclina, largo, meio, tracejada)
            assert isolados(255 - cor(linha * (x % 5 < 2))) == tracejada, "o ponto escuro conta igual ao claro"


def folha(pares, i, colunas):
    """`pares` é uma lista de (título, quadros)."""
    fonte = ImageFont.truetype(str(FONTE), 22)
    l, a = LARGURA * ZOOM + 6, ALTURA * ZOOM + 30
    tela = Image.new("RGB", (l * colunas, a * -(-len(pares) // colunas)), (40, 40, 40))
    lapis = ImageDraw.Draw(tela)
    for n, (titulo, quadros) in enumerate(pares):
        x, y = n % colunas * l, n // colunas * a
        tela.paste(Image.fromarray(quadros[i]).resize((LARGURA * ZOOM, ALTURA * ZOOM), Image.NEAREST), (x, y + 27))
        lapis.text((x + 4, y), titulo, font=fonte, fill="white")
    return tela


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    conferir()
    antes = Path(sys.argv[1]).resolve()
    metodos = [m for m in METODOS if m != "ref"]
    tarefas = [(antes, m) for m in metodos] + [(JOGO, "projeto")]
    with tempfile.TemporaryDirectory() as pasta:
        with ThreadPoolExecutor(3) as grupo:  # mais que isto enche a memória de vídeo
            feitos = list(grupo.map(lambda t: rodar(GODOT, "--path", t[0], "--fixed-fps", "60", "--script", "res://ferramentas/pontos.gd", "--", pasta, t[1], limite=90), tarefas))
        for (_, metodo), (certo, texto) in zip(tarefas, feitos):
            if not certo:
                print(f"{metodo}: a captura falhou.\n{texto}")
                return 1
        lugares = [p.name.removesuffix("_projeto.rgb") for p in sorted(Path(pasta).glob("*_projeto.rgb"))]
        lugares = PRINCIPAIS + [n for n in lugares if n not in PRINCIPAIS]
        quadros = {(n, m): np.fromfile(Path(pasta) / f"{n}_{m}.rgb", np.uint8).reshape(QUADROS, ALTURA, LARGURA, 3) for n in lugares for m in (*metodos, "projeto")}
    print(f"{'':20}" + "".join(f"{METODOS.get(m, 'corrigido'):>18}" for m in (*metodos, "projeto")))
    for n in lugares:
        print(f"{n:20}" + "".join(f"{np.mean([isolados(q) for q in quadros[n, m]]):18.1f}" for m in (*metodos, "projeto")))
    pares = [par for n in lugares for par in ((f"{n}: antes", quadros[n, "msaa8"]), (f"{n}: depois", quadros[n, "projeto"]))]
    (SAIDA / "pontos_antes_depois").mkdir(parents=True, exist_ok=True)
    for i in range(QUADROS):
        folha(pares, i, 6).save(SAIDA / "pontos_antes_depois" / f"{i + 1:02d}.png")
    filme = [folha(pares[:8], i, 4) for i in range(QUADROS)]
    filme[0].save(SAIDA / "pontos_antes_depois.png", save_all=True, append_images=filme[1:], duration=100, loop=0)
    folha([(f"{METODOS[m]}: {n}", quadros[n, m]) for n in PRINCIPAIS for m in metodos], 14, 5).save(SAIDA / "pontos_metodos_300.png")
    print(f"Gravado em {SAIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
