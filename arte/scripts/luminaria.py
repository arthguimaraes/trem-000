"""Luminária de parede do trem: caixa de ferro, refletor esmaltado, aro cromado articulado e vidro canelado.
Origem no meio da peça, na face da parede."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bmesh
from mathutils import Matrix, Vector

from kit import FRENTE, LONGE, Malha, circulo, em, exportar, perto, retangulo
from padroes import CHANFRO_METAL

LARGURA, ALTURA, RAIO = 0.240, 0.130, 0.032
DEITADO = Matrix.Rotation(math.radians(90), 4, "Y")  # +Z local vira +X
EIXO = (-0.0385, ALTURA / 2 + 0.0035)  # y e z da dobradiça do aro
LAMPADA = -0.0250  # distância da parede ao centro da lâmpada
CANELAS, PASSO = 27, 0.008


def vidro(aro):
    v = Malha("vidro", aro.origem, aro)
    a, b = CANELAS * PASSO / 2, 0.054
    colunas, linhas = CANELAS * 4, 6
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    def altura(x, z, canelura=0.0012):
        u, w = abs(x / a), abs(z / b)
        cheio = ((1 - min(u, 1) ** 6) * (1 - min(w, 1) ** 4)) ** 0.75
        return 0.0405 + 0.0190 * cheio + canelura * abs(math.sin(math.pi * (x + a) / PASSO)) * min(1, cheio * 4)

    # Duas faces: a de fora tem as caneluras, a de dentro é lisa, 3,5 mm atrás.
    xs = [-a + 2 * a * i / colunas for i in range(colunas + 1)]
    zs = [-b + 2 * b * j / linhas for j in range(linhas + 1)]
    fora = [[bm.verts.new((x, -altura(x, z), z)) for x in xs] for z in zs]
    dentro = [[bm.verts.new((x, 0.0035 - altura(x, z, 0), z)) for x in xs] for z in zs]
    faces = [(g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]) for g in (fora, dentro) for j in range(linhas) for i in range(colunas)]
    volta = [(0, i) for i in range(colunas)] + [(j, colunas) for j in range(linhas)]
    volta += [(linhas, i) for i in range(colunas, 0, -1)] + [(j, 0) for j in range(linhas, 0, -1)]
    for (j1, i1), (j2, i2) in zip(volta, volta[1:] + volta[:1]):
        faces.append((fora[j1][i1], fora[j2][i2], dentro[j2][i2], dentro[j1][i1]))
    for cantos in faces:
        for lp in bm.faces.new(cantos).loops:
            lp[uv].uv = (lp.vert.co.x, lp.vert.co.z)
    claro = lambda p: 0.25 + 0.75 * math.exp(-((p[0] - 0.010) / 0.055) ** 2 - (p[2] / 0.032) ** 2)
    v.juntar(bm, "vidro", em(0, 0, 0), None, claro, 2, True)
    return v


def gerar(saida, proposta=False):
    """`proposta` traz a correção da emenda do aro, que espera a aprovação do Arthur. Sem ela, sai a peça aprovada."""
    base = Malha("base")
    caixa = retangulo(LARGURA, ALTURA, RAIO, seg=8)
    base.pilha(caixa, [(0, 0), (0, 0.0335), (0.0012, 0.0355), (0.0060, 0.0355), (0.0072, 0.0340), (0.0078, 0.0040), (0.02, 0.0035)],
               "ferro_pintado", matriz=em(0, 0, 0, FRENTE),
               desgaste=lambda p: 0.15 + 0.5 * perto(p, (0, -0.035, -ALTURA / 2), (0.11, 0.02, 0.02)))
    # Peça separada: a luz de dentro bate só nela, e a da sala, só na caixa.
    refletor = Malha("refletor")
    refletor.pilha(caixa, [(0.0090, 0.0040), (0.0084, 0.0335), (0.0096, 0.0335), (0.0125, 0.0160), (0.0190, 0.0085), (0.0340, 0.0060)],
               "esmalte", matriz=em(0, 0, 0, FRENTE))
    # De longe, a borracha fica rente à caixa: a fresta de 1 mm em volta dela pontilhava.
    base.pilha(caixa, [(0, 0.0345), (0, 0.0390), (0.0060, 0.0390), (0.0060, 0.0345)] if LONGE else
               [(0.0010, 0.0350), (0.0004, 0.0368), (0.0010, 0.0386), (0.0060, 0.0386), (0.0060, 0.0350)],
               "borracha", anel=True, matriz=em(0, 0, 0, FRENTE))
    for x in (-0.082, 0.082):  # prendem a caixa na parede
        refletor.parafuso(em(x, -0.0060, 0, FRENTE), seg=16)
    # Soquete de porcelana sobre um pé de inox.
    refletor.caixa((-0.062, LAMPADA + 0.006, -0.011), (-0.040, -0.0055, 0.011), "inox_escovado", CHANFRO_METAL)
    refletor.pilha(circulo(0.0145, 28), [(0.0012, 0), (0, 0.0012), (0, 0.0100), (0.0010, 0.0112), (0.0010, 0.0128), (0, 0.0140), (0, 0.0300), (0.0012, 0.0312), (0.0045, 0.0312)],
               "esmalte", matriz=em(-0.066, LAMPADA, 0, DEITADO))
    ey, ez = EIXO
    for x in (-0.026, 0.0145):  # gomos fixos da dobradiça
        base.pilha(circulo(0.0042, 16), [(0.0006, 0), (0, 0.0006), (0, 0.0109), (0.0006, 0.0115)], "cromo", matriz=em(x, ey, ez, DEITADO))
        base.caixa((x + 0.001, ey + 0.001, ez - 0.006), (x + 0.0105, ey + 0.007, ez + 0.0005), "cromo", CHANFRO_METAL, seg=1)

    aro = Malha("aro", (0, ey, ez))
    # Quem troca a lâmpada segura o aro por baixo, junto dos parafusos.
    dedos = lambda p: 0.18 + 0.6 * max(perto(p, (x, -0.046, -ALTURA / 2), (0.05, 0.03, 0.03)) for x in (-0.085, 0.085))
    aro.pilha(retangulo(LARGURA, ALTURA, RAIO, seg=10),
              [(-0.0015, 0.0386), (-0.0015, 0.0440), (0.0025, 0.0483), (0.0120, 0.0483), (0.0160, 0.0440), (0.0160, 0.0386)] if LONGE else
              [(-0.0015, 0.0386), (-0.0015, 0.0430), (-0.0009, 0.0452), (0.0010, 0.0472), (0.0042, 0.0483), (0.0110, 0.0483),
               (0.0142, 0.0472), (0.0156, 0.0454), (0.0160, 0.0430), (0.0160, 0.0386)],
              "cromo", anel=True, matriz=em(0, 0, 0, FRENTE), desgaste=dedos, espelho=proposta)
    if proposta:
        # Um risco comprido da textura atravessava o aro no começo da curva e parecia corte de solda.
        # Neste ponto da textura, nenhum risco atravessa os quatro cantos.
        for f in aro.bm.faces:
            for lp in f.loops:
                lp[aro.uv].uv += Vector((0.055, 0.020))
    aro.pilha(circulo(0.0042, 16), [(0.0006, 0), (0, 0.0006), (0, 0.0274), (0.0006, 0.0280)], "cromo", matriz=em(-0.0140, ey, ez, DEITADO))
    aro.caixa((-0.0130, ey - 0.007, ez - 0.006), (0.0130, ey - 0.001, ez + 0.0005), "cromo", CHANFRO_METAL, seg=1)
    for x, giro in ((-0.085, 0.25), (0.085, 1.35)):
        aro.parafuso(em(x, -0.0483, -ALTURA / 2 + 0.0077, FRENTE), giro, seg=20)

    # Presilhas que seguram o vidro no aro, por trás.
    for x in (-0.106, 0.106):
        for z in (-0.028, 0.028):
            aro.caixa((x - 0.006, -0.0372, z - 0.005), (x + 0.006, -0.0360, z + 0.005), "inox_escovado", 0.0004)

    # Lâmpada leitosa: é opaca, então continua visível através do vidro canelado.
    lampada = Malha("lampada", (0.010, LAMPADA, 0))
    lampada.pilha(circulo(0.0085, 20), [(0.001, 0), (0, 0.001), (0, 0.0080), (0.001, 0.0090)], "inox_escovado", matriz=em(-0.0375, LAMPADA, 0, DEITADO))
    lampada.pilha(circulo(0.0125, 24),
                  [(0.0045, 0), (0.0040, 0.0040), (0.0012, 0.0110), (0, 0.0170), (0, 0.0580), (0.0010, 0.0660), (0.0040, 0.0730), (0.0080, 0.0765), (0.0115, 0.0775)],
                  "esmalte", matriz=em(-0.0290, LAMPADA, 0, DEITADO), emissao=1.0)
    exportar(saida, [base, refletor, aro] + ([] if LONGE else [vidro(aro), lampada]), (LARGURA + 0.003, 0.0498 if LONGE else 0.0607, ALTURA + 0.0092))


if __name__ == "__main__":
    saida, *resto = sys.argv[sys.argv.index("--") + 1:]
    gerar(saida, "proposta" in resto)
