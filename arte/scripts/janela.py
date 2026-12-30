"""Janela fixa do trem: vidro com borracha, moldura interna aparafusada, moldura externa rebitada e peitoril.
Origem no meio do vão, na face interna da parede. A frente (-Y) é o lado de dentro."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kit import COSTAS, FRENTE, LONGE, Malha, em, exportar, perto, retangulo
from padroes import CHANFRO_METAL as C, CHANFRO_MOVEL, JANELA, PAREDE_ESPESSURA as E

LARGURA, ALTURA, _ = JANELA
RAIO, ABA = 0.060, 0.038
VIDRO = -0.052  # distância da face interna até o vidro


def gerar(saida):
    j = Malha("moldura")
    vao = retangulo(LARGURA, ALTURA, RAIO, seg=11, lados=(8, 6))
    aba = retangulo(LARGURA + 2 * ABA, ALTURA + 2 * ABA, RAIO + ABA, seg=11, lados=(8, 6))
    vao_liso, aba_lisa = retangulo(LARGURA, ALTURA, RAIO, seg=11), retangulo(LARGURA + 2 * ABA, ALTURA + 2 * ABA, RAIO + ABA, seg=11)  # onde ninguém gasta
    baixo = -ALTURA / 2
    # Quem olha para fora apoia a mão na moldura, embaixo e do lado.
    mao = lambda p: 0.15 + 0.6 * perto(p, (0.20, 0, baixo), (0.30, 0.1, 0.07)) + 0.45 * perto(p, (LARGURA / 2, 0, -0.05), (0.07, 0.1, 0.16))
    # De longe, sai só a quina de fora, que pontilhava. A crista fica inteira: com menos faces, ela é que virava tracejado.
    quina = [(0, 0.0040)] if LONGE else [(0, 0.0040), (C, 0.0055)]
    j.pilha(aba, [(0, 0), *quina, (0.0060, 0.0068), (0.0300, 0.0110), (0.0360, 0.0115), (0.0410, 0.0100), (0.0430, 0.0065), (0.0430, 0)],
            "inox_escovado", anel=True, matriz=em(0, 0, 0, FRENTE), desgaste=mao, enxugar=False)
    # Requadro pintado, inclinado para a luz entrar.
    j.pilha(vao, [(0.0005, 0.0010), (0.0065, 0.0010), (0.0170, VIDRO + 0.012), (0.0170, VIDRO + 0.002), (0.0005, VIDRO + 0.002)],
            "ferro_pintado", anel=True, matriz=em(0, 0, 0, FRENTE), desgaste=lambda p: 0.12 + 0.5 * perto(p, (0.2, -0.02, baixo), (0.3, 0.05, 0.05)))
    # Borracha em U: abraça o vidro dos dois lados.
    v = VIDRO
    j.pilha(vao_liso, [(0.0150, v + 0.0115), (0.0200, v + 0.0125), (0.0245, v + 0.0105), (0.0260, v + 0.0065), (0.0270, v + 0.0042), (0.0270, v - 0.0042),
                  (0.0260, v - 0.0065), (0.0245, v - 0.0105), (0.0200, v - 0.0125), (0.0150, v - 0.0115)],
            "borracha", anel=True, matriz=em(0, 0, 0, FRENTE), desgaste=lambda p: 0.2)
    # Do lado de fora: requadro de inox, com moldura rebitada na chapa do carro.
    j.pilha(vao_liso, [(0.0005, -E - 0.001), (0.0058, -E - 0.001), (0.0170, v - 0.012), (0.0170, v - 0.003), (0.0005, v - 0.003)],
            "inox_escovado", anel=True, matriz=em(0, 0, 0, FRENTE))
    j.pilha(aba_lisa, [(0, 0), (0, 0.0030), (C, 0.0040), (0.0360, 0.0040), (0.0400, 0.0060), (0.0440, 0.0050), (0.0440, 0)],
            "inox_escovado", anel=True, matriz=em(0, E, 0, COSTAS), desgaste=lambda p: 0.1)

    largo, alto = LARGURA / 2 + ABA * 0.52, ALTURA / 2 + ABA * 0.52
    for x in (-0.33, 0, 0.33):
        for z in (-alto, alto):
            if z > 0 or x:  # embaixo, no meio, está o peitoril
                j.parafuso(em(x, -0.0087, z, FRENTE), seg=12)
    for x in (-largo, largo):
        for z in (-0.22, 0, 0.22):
            j.parafuso(em(x, -0.0087, z, FRENTE), seg=12)
    n = 11
    for i in range(n):
        x = -0.39 + 0.78 * i / (n - 1)
        for z in (-alto - 0.004, alto + 0.004):
            j.rebite(em(x, E + 0.0040, z, COSTAS), seg=6)
    for i in range(7):
        z = -0.285 + 0.57 * i / 6
        for x in (-largo - 0.004, largo + 0.004):
            j.rebite(em(x, E + 0.0040, z, COSTAS), seg=6)

    # Peitoril de madeira, raso, só para o cotovelo. A borda levantada segura um copo no balanço.
    topo = baixo - ABA - (0 if LONGE else 0.002)  # de longe, a parede clara pontilhava nesta fresta
    cotovelo = lambda p: 0.12 + 0.78 * perto(p, (-0.17, -0.05, topo), (0.17, 0.05, 0.03))
    j.caixa((-0.44, -0.075, topo - 0.018), (0.44, 0.0, topo), "jacaranda_verniz", CHANFRO_MOVEL, seg=2, veio=0, divisoes=(12, 3, 1), desgaste=cotovelo)
    j.caixa((-0.44, -0.079, topo - 0.018), (0.44, -0.0745, topo + 0.005), "inox_escovado", C, veio=0, divisoes=(8, 1, 1), desgaste=cotovelo)
    for x in (-0.32, 0.32):
        j.perfil([(0, topo - 0.018), (0, topo - 0.075), (-0.004, topo - 0.075), (-0.010, topo - 0.040), (-0.060, topo - 0.022), (-0.060, topo - 0.018)],
                 x - 0.011, x + 0.011, "inox_escovado")
        j.parafuso(em(x, -0.0058, topo - 0.064, FRENTE), seg=12)

    vidro = Malha("vidro", pai=j)
    vidro.pilha(vao_liso, [(0.0200, v - 0.004), (0.0200, v + 0.004)], "vidro", matriz=em(0, 0, 0, FRENTE), tinta=lambda p: 1.0)
    exportar(saida, [j] if LONGE else [j, vidro], (LARGURA + 2 * ABA, 0.1755, ALTURA + 2 * ABA + 0.077))


if __name__ == "__main__":
    gerar(sys.argv[sys.argv.index("--") + 1])
