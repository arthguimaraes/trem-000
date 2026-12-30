"""Módulo de parede do carro, com o vão da janela. Por dentro, jacarandá até o peitoril e laminado acima; por fora, inox canelado.
Origem no chão, no meio do módulo, na face interna. A frente (-Y) é o lado de dentro. A janela é outra peça, presa no encaixe."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import COSTAS, FRENTE, Malha, em, exportar, perto
from padroes import CHANFRO_METAL as C, CHANFRO_MOVEL, JANELA, MODULO, PAREDE_ALTURA as H, PAREDE_ESPESSURA as E

X = MODULO / 2
VX, V0, V1 = JANELA[0] / 2, JANELA[2] - JANELA[1] / 2, JANELA[2] + JANELA[1] / 2
RODAPE, LAMBRI = 0.110, 0.800
JUNTA = 0.030  # mata-junta, centrada no encontro com o módulo vizinho: casa também com a parede do outro lado
CANELURAS, FAIXA = 14, (0.060, 0.900)


def em_volta_do_vao(m, y0, y1, z0, z1, material, chanfro, **resto):
    """Quatro chapas em volta do vão, com a textura contínua. A moldura da janela cobre as emendas de dentro."""
    igual = lambda a, b, eixo, v: abs(a[eixo] - v) < 1e-5 and abs(b[eixo] - v) < 1e-5
    emenda = lambda a, b: any(igual(a, b, 0, x) for x in (-VX, VX)) or any(igual(a, b, 2, z) for z in (V0, V1))
    for a, b in (((-X, z0), (-VX, z1)), ((VX, z0), (X, z1)), ((-VX, z0), (VX, V0)), ((-VX, V1), (VX, z1))):
        estado = m.sorte.getstate()
        m.caixa((a[0], y0, a[1]), (b[0], y1, b[1]), material, chanfro, junta=emenda, fio=0, **resto)
        m.sorte.setstate(estado)
    m.sorte.random()


def gerar(saida):
    p = Malha("parede")
    # Miolo: a estrutura que se vê pela lateral, no carro cortado.
    em_volta_do_vao(p, 0.010, E - 0.010, 0, H, "ferro_pintado", 0)

    # Por dentro.
    pe = lambda q: 0.2 + 0.6 * perto(q, (0.1, q.y, 0.06), (0.55, 1, 0.06))
    p.perfil([(0.012, 0), (-0.016, 0), (-0.016, 0.004), (-0.0085, 0.012), (-0.0050, 0.026), (-0.0050, RODAPE - 0.006), (-0.0035, RODAPE - 0.002), (0.0, RODAPE), (0.012, RODAPE)],
             -X, X, "inox_escovado", desgaste=pe, divisoes=6)
    for x in (-0.40, 0.0, 0.40):
        p.parafuso(em(x, -0.0050, 0.085, FRENTE))
    # Dois painéis de folha de madeira, separados por um friso.
    joelho = lambda q: 0.10 + 0.5 * perto(q, (0.12, q.y, 0.60), (0.35, 1, 0.16))
    dentro = -X + JUNTA / 2
    meio = (dentro + X) / 2
    for a, b in ((dentro, meio - 0.005), (meio + 0.005, X)):
        p.caixa((a, 0.0, RODAPE + 0.001), (b, 0.012, LAMBRI), "jacaranda_verniz", CHANFRO_MOVEL, divisoes=(4, 1, 6), desgaste=joelho,
                cortes=((0, a + 0.03), (0, b - 0.03), (2, RODAPE + 0.03), (2, LAMBRI - 0.03)))
    p.caixa((meio - 0.0065, -0.0025, RODAPE), (meio + 0.0065, 0.011, LAMBRI), "inox_escovado", C)
    # Friso de inox no alto do lambri: guarda a quina da madeira.
    p.perfil([(0.011, LAMBRI - 0.004), (-0.004, LAMBRI - 0.004), (-0.0075, LAMBRI), (-0.0090, LAMBRI + 0.009), (-0.0075, LAMBRI + 0.018), (-0.004, LAMBRI + 0.022), (0.011, LAMBRI + 0.022)],
             -X, X, "inox_escovado", desgaste=lambda q: 0.35, divisoes=4)
    em_volta_do_vao(p, 0.0, 0.012, LAMBRI + 0.021, H, "laminado", CHANFRO_MOVEL, cortes=((0, -X + JUNTA + 0.03), (0, X - JUNTA - 0.03), (2, LAMBRI + 0.055)), desgaste=lambda q: 0.10)
    p.caixa((-X - JUNTA / 2, -0.0035, 0), (-X + JUNTA / 2, 0.012, H), "inox_escovado", C, divisoes=(1, 1, 8), desgaste=lambda q: 0.15 + 0.4 * perto(q, (q.x, q.y, 1.05), (1, 1, 0.3)))
    for i in range(8):
        p.parafuso(em(-X, -0.0035, 0.16 + i * (H - 0.24) / 7, FRENTE))

    # Por fora: faixa canelada embaixo da janela e chapa lisa em volta dela.
    z0, z1 = FAIXA
    passo = (z1 - z0) / CANELURAS
    contorno = [(E - 0.012, z0), (E, z0)]
    for i in range(CANELURAS):
        z = z0 + passo * i
        contorno += [(E, z + passo * 0.10)] if i else []
        for g in (0, 45, 90, 135, 180):
            contorno.append((E + 0.012 * math.sin(math.radians(g)), z + passo * (0.5 - 0.36 * math.cos(math.radians(g)))))
    contorno += [(E, z1), (E - 0.012, z1)]
    p.perfil(contorno, -X, X, "inox_escovado")
    p.caixa((-X, E - 0.011, 0), (X, E + 0.002, z0 + 0.001), "inox_escovado", C, veio=0)
    em_volta_do_vao(p, E - 0.012, E, z1 - 0.001, H, "inox_escovado", C, veio=0)
    p.caixa((-X, E - 0.002, z1 - 0.004), (X, E + 0.005, z1 + 0.022), "inox_escovado", C, veio=0)
    for i in range(11):
        p.rebite(em(-X + 0.0625 + i * 0.1125, E + 0.005, z1 + 0.009, COSTAS))
    for i in range(9):  # emenda da chapa com o módulo vizinho
        p.rebite(em(-X + 0.018, E, z1 + 0.075 + i * (H - z1 - 0.12) / 8, COSTAS))
    for i in range(11):
        p.rebite(em(-X + 0.0625 + i * 0.1125, E, H - 0.025, COSTAS))
    exportar(saida, [p], (MODULO + JUNTA / 2, E + 0.028, H), encaixes=[("encaixe_janela", p, (0, 0, JANELA[2]))])


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
