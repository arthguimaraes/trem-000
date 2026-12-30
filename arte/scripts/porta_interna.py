"""Porta interna com batente e dobradiças. A folha abre para a frente (-Y), que é o lado da cabine.
Origem no chão, no meio do vão. A maçaneta é outra peça, instanciada na cena da Godot."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mathutils import Matrix

from kit import LONGE, COSTAS, FRENTE, Malha, circulo, em, exportar, perto, retangulo
from padroes import CHANFRO_ESTRUTURA, CHANFRO_METAL, CHANFRO_MOVEL, PORTA_ALTURA, PORTA_LARGURA

FOLGA, PISO = 0.003, 0.008
X1 = PORTA_LARGURA / 2
Z0, Z1 = PISO, PISO + PORTA_ALTURA
FRENTE_Y, FUNDO_Y = -0.0375, 0.0375  # batente
FOLHA_Y = (FRENTE_Y, FRENTE_Y + 0.035)
PERFIL = 0.045  # face do batente
VAO = X1 + FOLGA
MONTANTE = 0.095
TRAVESSAS = ((Z0, Z0 + 0.20), (0.930, 1.070), (Z1 - 0.095, Z1))
EIXO = (-X1 - FOLGA / 2, FRENTE_Y - 0.0085)
MACANETA = (X1 - MONTANTE / 2, 1.02)
GRADE = (0.36, 0.14, 0.40)  # largura, altura e centro do respiro
FURO = (0.985, 1.045, 0.008)  # encaixe do trinco no batente


def igual(a, b, eixo, *valores):
    return any(abs(a[eixo] - v) < 1e-5 and abs(b[eixo] - v) < 1e-5 for v in valores)


def mao(p):
    """Onde se empurra a porta: em volta da maçaneta e na quina, um palmo acima."""
    x, z = MACANETA
    return max(0.85 * perto(p, (x, p[1], z - 0.06), (0.075, 1, 0.24)), perto(p, (X1, p[1], z + 0.16), (0.045, 1, 0.24)))


def folha():
    f = Malha("folha", (*EIXO, 0))
    f.sorte.seed("folha 2")  # a semente do nome põe uma mancha da foto ao lado da maçaneta
    y0, y1 = FOLHA_Y
    madeira = "jacaranda_verniz"
    pes = lambda p: max(mao(p), 0.6 * perto(p, (0.05, p[1], Z0), (0.5, 1, 0.05)))
    for lado in (-1, 1):
        a, b = sorted((lado * X1, lado * (X1 - MONTANTE)))
        dentro = lado * (X1 - MONTANTE)
        f.caixa((a, y0, Z0), (b, y1, Z1), madeira, CHANFRO_MOVEL, desgaste=pes, divisoes=(2, 1, 7 if lado > 0 else 1),
                junta=lambda p, q, d=dentro: igual(p, q, 0, d))
    dentro = X1 - MONTANTE
    for z0, z1 in TRAVESSAS:
        f.caixa((-dentro, y0, z0), (dentro, y1, z1), madeira, CHANFRO_MOVEL, veio=0, desgaste=pes,
                junta=lambda p, q: igual(p, q, 0, -dentro, dentro))

    # Almofadas rebaixadas. A de baixo tem o vão do respiro, e a emenda fica atrás da moldura de inox.
    p0, p1 = y0 + 0.0115, y1 - 0.0115
    x = dentro + 0.004
    f.caixa((-x, p0, TRAVESSAS[1][1] - 0.004), (x, p1, TRAVESSAS[2][0] + 0.004), madeira)
    base, topo = TRAVESSAS[0][1] - 0.004, TRAVESSAS[1][0] + 0.004
    gx, gz0, gz1 = GRADE[0] / 2 - 0.012, GRADE[2] - GRADE[1] / 2 + 0.012, GRADE[2] + GRADE[1] / 2 - 0.012
    baixo = Malha("almofada de baixo")  # mesma semente: os quatro pedaços saem da mesma folha de madeira
    salto = baixo.sorte.getstate()
    guardado = f.sorte.getstate()
    for a, b in (((-x, base), (x, gz0)), ((-x, gz1), (x, topo)), ((-x, gz0), (-gx, gz1)), ((gx, gz0), (x, gz1))):
        f.sorte.setstate(salto)
        f.caixa((a[0], p0, a[1]), (b[0], p1, b[1]), madeira)
    f.sorte.setstate(guardado)

    moldura = [(0, -0.002), (0, 0.0098), (0.0022, 0.0106), (0.0046, 0.0098), (0.0085, 0.0056), (0.0122, 0.0004), (0.0122, -0.002)]
    if LONGE:  # uma face só, rente ao montante: o verniz acendia em pontos cada degrau de 2 a 4 mm
        moldura = [(0, -0.002), (0, 0.0112), (0.0122, 0.0004), (0.0122, -0.002)]
    for giro, y in ((FRENTE, p0), (COSTAS, p1)):
        for z0, z1 in ((TRAVESSAS[0][1], TRAVESSAS[1][0]), (TRAVESSAS[1][1], TRAVESSAS[2][0])):
            f.pilha(retangulo(2 * dentro, z1 - z0, 0.0006, seg=1),
                    moldura, madeira, anel=True, matriz=em(0, y, (z0 + z1) / 2, giro))
        f.pilha(retangulo(GRADE[0], GRADE[1], 0.006, seg=2),
                [(0, -0.001), (0, 0.0022), (CHANFRO_METAL, 0.0032), (0.0135, 0.0032), (0.0145, 0.0022), (0.0145, -0.001)],
                "inox_escovado", anel=True, matriz=em(0, y, GRADE[2], giro), desgaste=lambda p: 0.2)
        fora = -1 if giro is FRENTE else 1
        for sx in (-1, 1):
            for sz in (-1, 1):
                f.parafuso(em(sx * (GRADE[0] / 2 - 0.0072), y + fora * 0.0032, GRADE[2] + sz * (GRADE[1] / 2 - 0.0072), giro))
        # Chapa de proteção contra sapato e mala.
        face = FOLHA_Y[0] if fora < 0 else FOLHA_Y[1]
        ys = sorted((face, face + fora * 0.0015))
        f.caixa((-0.305, ys[0], 0.020), (0.305, ys[1], 0.180), "inox_escovado", CHANFRO_METAL, veio=0, divisoes=(5, 1, 2),
                desgaste=lambda p: 0.25 + 0.65 * perto(p, (0.06, p[1], 0.05), (0.27, 1, 0.09)))
        for px in (-0.293, 0.293):
            for pz in (0.032, 0.168):
                f.parafuso(em(px, face + fora * 0.0015, pz, giro))

    # Lâminas do respiro: deixam o ar passar e não deixam ver a cabine.
    n = 5
    for i in range(n):
        z = gz0 + (gz1 - gz0) * (i + 0.5) / n
        f.caixa((-gx - 0.003, -0.0135, -0.0007), (gx + 0.003, 0.0135, 0.0007), "inox_escovado", veio=0, fio=0,
                matriz=em(0, (p0 + p1) / 2, z, Matrix.Rotation(math.radians(38), 4, "X")))

    # Testa da fechadura e trinco, na espessura da folha.
    ym = sum(FOLHA_Y) / 2
    f.caixa((X1 - 0.002, ym - 0.010, 0.935), (X1 + 0.0010, ym + 0.010, 1.105), "inox_escovado", CHANFRO_METAL, desgaste=lambda p: 0.5)
    lado = Matrix.Rotation(math.radians(90), 4, "Y")
    for z in (0.950, 1.090):
        f.parafuso(em(X1 + 0.0010, ym, z, lado), raio=0.0034)
    f.caixa((X1 - 0.002, ym - 0.0065, 1.002), (X1 + 0.0105, ym + 0.0065, 1.028), "cromo", CHANFRO_METAL, desgaste=lambda p: 0.9)
    return f


def batente():
    b = Malha("batente")
    topo = Z1 + FOLGA
    fora = VAO + PERFIL
    inox = "inox_escovado"
    toque = lambda p: 0.18 + 0.55 * perto(p, (VAO, FRENTE_Y, 1.1), (0.06, 0.05, 0.35))
    b.caixa((-fora, FRENTE_Y, 0), (-VAO, FUNDO_Y, topo), inox, CHANFRO_ESTRUTURA, seg=2, junta=lambda p, q: igual(p, q, 2, 0, topo), desgaste=toque)
    # O lado do trinco é dividido em volta do furo, sem marca de emenda.
    z0, z1, meio = FURO
    ym = sum(FOLHA_Y) / 2
    corte = lambda p, q: igual(p, q, 2, 0, z0, z1, topo) or igual(p, q, 1, ym - meio, ym + meio) or igual(p, q, 0, VAO + 0.014)
    for a, c in (((VAO, FRENTE_Y, 0), (fora, FUNDO_Y, z0)), ((VAO, FRENTE_Y, z1), (fora, FUNDO_Y, topo)),
                 ((VAO, FRENTE_Y, z0), (fora, ym - meio, z1)), ((VAO, ym + meio, z0), (fora, FUNDO_Y, z1))):
        estado = b.sorte.getstate()
        b.caixa(a, c, inox, CHANFRO_ESTRUTURA, seg=2, junta=corte, fio=0, desgaste=toque, divisoes=(1, 1, 3 if c[2] - a[2] > 0.5 else 1))
        b.sorte.setstate(estado)
    b.caixa((VAO + 0.014, ym - meio, z0), (fora - 0.004, ym + meio, z1), inox)
    b.caixa((-fora, FRENTE_Y, topo), (fora, FUNDO_Y, topo + PERFIL), inox, CHANFRO_ESTRUTURA, seg=2, veio=0, junta=lambda p, q: igual(p, q, 2, topo))

    # Batedeira atrás da folha, com o cordão de borracha que a porta comprime ao fechar.
    y0 = FOLHA_Y[1]
    for a, c, veio in (((-VAO, -VAO + 0.014), (0.005, topo), 2), ((VAO - 0.014, VAO), (0.005, topo), 2), ((-VAO, VAO), (topo - 0.014, topo), 0)):
        b.caixa((a[0], y0 + 0.004, c[0]), (a[1], FUNDO_Y - 0.003, c[1]), inox, CHANFRO_MOVEL, veio=veio)
    for a, c, veio in (((-VAO + 0.003, -VAO + 0.012), (0.005, topo - 0.003), 2), ((VAO - 0.012, VAO - 0.003), (0.005, topo - 0.003), 2),
                       ((-VAO + 0.003, VAO - 0.003), (topo - 0.012, topo - 0.003), 0)):
        b.caixa((a[0], y0, c[0]), (a[1], y0 + 0.005, c[1]), "borracha", 0.0018, veio=veio)

    # Contratesta do trinco.
    lado = Matrix.Rotation(math.radians(-90), 4, "Y")
    zc = (z0 + z1) / 2
    b.pilha(retangulo(0.116, 0.022, 0.003, seg=2), [(0, -0.001), (0, 0.0006), (0.0005, 0.0010), (0.0028, 0.0010), (0.0032, 0.0006), (0.0032, -0.001)],
            inox, anel=True, matriz=em(VAO, ym, zc, lado), desgaste=lambda p: 0.8)
    for z in (zc - 0.049, zc + 0.049):
        b.caixa((VAO - 0.0008, ym - 0.0090, z - 0.0080 - (0.011 if z < zc else 0)), (VAO + 0.001, ym + 0.0090, z + 0.0080 + (0.011 if z > zc else 0) - 0.003), inox)
        b.parafuso(em(VAO - 0.0008, ym, z, lado), raio=0.0034)

    # Soleira com frisos. O pé gasta o meio.
    pisado = lambda p: 0.2 + 0.7 * perto(p, (0.03, 0, 0), (0.26, 0.2, 0.2))
    b.caixa((-VAO, FRENTE_Y, 0), (VAO, FUNDO_Y, 0.004), inox, CHANFRO_METAL, veio=0, divisoes=(6, 1, 1), desgaste=pisado)
    for i in range(5):
        y = -0.024 + 0.012 * i
        b.caixa((-VAO + 0.05, y - 0.0018, 0.0035), (VAO - 0.05, y + 0.0018, 0.0050), inox, veio=0, fio=0, desgaste=pisado)
    for x in (-VAO + 0.025, VAO - 0.025):
        b.parafuso(em(x, 0.012, 0.004))

    for giro, y in ((FRENTE, FRENTE_Y), (COSTAS, FUNDO_Y)):
        for z in (0.12, 0.72, 1.32, 1.90):
            for sx in (-1, 1):
                # Do lado da dobradiça, o parafuso fica fora do alcance da aba.
                b.parafuso(em(sx * (VAO + PERFIL * 0.72), y, z, giro))
    return b


def dobradicas(b, f):
    """Três dobradiças de sobrepor. Cada aba e cada gomo pertencem à peça em que estão presos."""
    ex, ey = EIXO
    for z in (0.27, 0.98, 1.69):
        for dono, sx in ((b, -1), (f, 1)):
            xs = sorted((ex + sx * 0.0012, ex + sx * 0.0310))
            dono.caixa((xs[0], FRENTE_Y - 0.0035, z - 0.055), (xs[1], FRENTE_Y + 0.0002, z + 0.055), "cromo", CHANFRO_METAL, desgaste=lambda p: 0.3)
            for dz in (-0.036, 0.036):
                dono.parafuso(em(ex + sx * 0.0215, FRENTE_Y - 0.0035, z + dz, FRENTE), seg=12)
        for dono, z0, z1 in ((b, -0.055, -0.0195), (f, -0.0185, 0.0185), (b, 0.0195, 0.055)):
            h = z1 - z0
            dono.pilha(circulo(0.0085, 14), [(0.0012, 0), (0, 0.0012), (0, h - 0.0012), (0.0012, h)], "cromo",
                       matriz=em(ex, ey, z + z0), desgaste=lambda p: 0.35)
        # Pino que atravessa os gomos: aparece nas juntas e termina em botão nas duas pontas.
        b.pilha(circulo(0.0085, 14), [(0.0035, -0.0620), (0.0014, -0.0597), (0.0036, -0.0560), (0.0036, 0.0560), (0.0014, 0.0597), (0.0035, 0.0620)], "cromo",
                matriz=em(ex, ey, z), desgaste=lambda p: 0.35)


def gerar(saida):
    b, f = batente(), folha()
    dobradicas(b, f)
    exportar(saida, [b, f], (2 * (VAO + PERFIL), 0.0935, Z1 + FOLGA + PERFIL),
             encaixes=[("encaixe_cabine", f, (MACANETA[0], FOLHA_Y[0], MACANETA[1])), ("encaixe_corredor", f, (MACANETA[0], FOLHA_Y[1], MACANETA[1]))])


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
