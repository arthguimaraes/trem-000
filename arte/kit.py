"""Peças comuns a todos os modelos: formas, parafuso, desgaste, validação e exportação.

No Blender, a frente de todo modelo aponta para -Y e o chão é Z = 0.
Cada vértice leva os pesos na cor, lidos pelos materiais da Godot:
  R = desgaste por contato, G = quanto o ponto é aberto (0 = fresta), B = quanto emite luz.
O alfa separa a segunda cor do esmalte: 1 = cor de base, 0 = letra ou friso pintado.
O UV está em metros, para a textura ter sempre o tamanho real.
"""
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

import padroes

FONTE = Path(__file__).resolve().parent.parent / "jogo" / "fontes" / "BarlowCondensed-SemiBold.ttf"
VERTICAL = Matrix.Identity(4)
FRENTE = Matrix.Rotation(math.radians(90), 4, "X")  # +Z local vira -Y: sai da parede para quem olha
COSTAS = Matrix.Rotation(math.radians(-90), 4, "X")
# Nível de detalhe, em metros: `longe=0.0025` depois do `--`. Chanfro e friso menores que isto somem, porque vistos
# de longe ocupam menos de um pixel e viram pontos claros (seção 7.10). Zero é o modelo aprovado, sem mudança.
LONGE = next((float(a[6:]) for a in sys.argv if a.startswith("longe=")), 0.0)


def em(x, y, z, giro=VERTICAL):
    return Matrix.Translation((x, y, z)) @ giro


def perto(p, centro, raio):
    """1 no centro, 0 a partir do raio. O raio pode ter um valor por eixo."""
    raio = raio if hasattr(raio, "__len__") else (raio,) * 3
    d = math.sqrt(sum(((a - b) / r) ** 2 for a, b, r in zip(p, centro, raio)))
    return max(0.0, 1.0 - d * d) if d < 1 else 0.0


def enxuto(pontos, anel):
    """Tira do perfil os pontos que mal saem da reta entre os vizinhos. Só age no nível de detalhe."""
    if not LONGE:
        return pontos

    def reta(trecho):
        a, b = Vector(trecho[0]), Vector(trecho[-1])
        d = b - a
        longe = [(abs((Vector(p) - a).cross(d)) / d.length if d.length else (Vector(p) - a).length) for p in trecho]
        i = max(range(len(trecho)), key=longe.__getitem__)
        return [trecho[0], trecho[-1]] if longe[i] < LONGE / 2 else reta(trecho[:i + 1])[:-1] + reta(trecho[i:])

    pontos = list(pontos)
    if not anel:
        return reta(pontos)
    # Corta o anel no ponto mais distante do primeiro. Um anel precisa de três pontos para ter volume.
    i = max(range(len(pontos)), key=lambda i: math.dist(pontos[0], pontos[i]))
    novo = reta(pontos[:i + 1])[:-1] + reta(pontos[i:] + pontos[:1])[:-1]
    return novo if len(novo) > 2 else pontos


def retangulo(largura, altura, raio, seg=5, lados=(1, 1)):
    """Contorno arredondado. Devolve função que dá o contorno recuado de d. `lados` divide os trechos retos."""
    def contorno(d):
        l, a, r = largura / 2 - d, altura / 2 - d, max(raio - d, 0.0004)
        pontos = []
        for canto, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(seg + 1):
                ang = math.pi / 2 * (canto + i / seg)
                pontos.append((sx * (l - r) + r * math.cos(ang), sy * (a - r) + r * math.sin(ang)))
            n = lados[canto % 2]
            for i in range(1, n):
                t = 1 - 2 * i / n
                pontos.append(((l - r) * t * sy, a * sy) if canto % 2 == 0 else (l * sx, (a - r) * t * sy))
        return pontos
    return contorno


def circulo(raio, seg=24):
    def contorno(d):
        r = max(raio - d, 0.0002)
        return [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    return contorno


class Malha:
    """Uma peça móvel ou fixa do modelo. Vira um nó da Godot, com origem no eixo dado."""

    def __init__(self, nome, origem=(0, 0, 0), pai=None):
        self.nome, self.origem, self.pai = nome, Vector(origem), pai
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.cor = self.bm.verts.layers.float_color.new("peso")
        self.fresta = self.bm.verts.layers.float.new("fresta")
        self.materiais = []
        self.sorte = random.Random(nome)

    def juntar(self, bm, material, matriz, desgaste, emissao, veio, uv_pronto, fresta=None, tinta=None, colada=False, orientada=False):
        assert material in padroes.MATERIAIS, f"{self.nome}: material fora da biblioteca: {material}"
        soltas = [e for e in bm.edges if len(e.link_faces) != 2]
        assert colada or not soltas, f"{self.nome}: malha aberta em {len(soltas)} arestas ({material})"
        if not colada and not orientada:  # em letra fina e curva, o Blender erra o lado de fora
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            if bm.calc_volume(signed=True) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.transform(matriz)
        bm.normal_update()
        if material not in self.materiais:
            self.materiais.append(material)
        indice = self.materiais.index(material)
        origem_uv = bm.loops.layers.uv.active
        # Cada peça de madeira sai de outro ponto da folha: o mesmo nó não se repete lado a lado.
        salto = Vector((self.sorte.random(), self.sorte.random())) * 2.4
        novos = {}
        for v in bm.verts:
            n = novos[v] = self.bm.verts.new(v.co)
            n[self.cor] = (min(1, max(0, desgaste(v.co))) if desgaste else 0.0, 1.0, emissao(v.co) if callable(emissao) else emissao, 1.0 - tinta(v.co) if tinta else 1.0)
            n[self.fresta] = fresta(v.co) if fresta else 0.0
        # O extrude devolve as faces em ordem que muda a cada execução. A ordem fixa mantém o arquivo idêntico.
        bm.verts.index_update()
        voltas = []
        for f in bm.faces:
            lacos = list(f.loops)
            k = min(range(len(lacos)), key=lambda i: lacos[i].vert.index)
            voltas.append((lacos[k:] + lacos[:k], f))
        for lacos, f in sorted(voltas, key=lambda v: [lo.vert.index for lo in v[0]]):
            nova = self.bm.faces.new([novos[lo.vert] for lo in lacos])
            nova.material_index, nova.smooth = indice, True
            for lo, ln in zip(lacos, nova.loops):
                if uv_pronto:
                    ln[self.uv].uv = lo[origem_uv].uv
                else:
                    u, v = self._projetar(lo.vert.co, f.normal, veio)
                    # O veio da madeira corre em V na foto; o escovado do inox corre em U.
                    ln[self.uv].uv = Vector((v, u) if material == "inox_escovado" else (u, v)) + salto
        bm.free()

    @staticmethod
    def _projetar(p, normal, veio):
        """Projeção em caixa. `veio` é o eixo (0, 1 ou 2) que corre no sentido V da textura."""
        plano = max(range(3), key=lambda i: abs(normal[i]))
        eixos = [i for i in range(3) if i != plano]
        v = veio if veio in eixos else eixos[1]
        u = eixos[0] if eixos[1] == v else eixos[1]
        return Vector((p[u], p[v]))

    def caixa(self, minimo, maximo, material, chanfro=0.0, *, junta=None, divisoes=(1, 1, 1), veio=2,
              desgaste=None, matriz=VERTICAL, seg=1, fio=0.0006, cortes=()):
        """Caixa com chanfro. `junta(a, b)` diz quais arestas encostam em outra peça e levam só o `fio`.
        `cortes` são planos (eixo, valor): perto de uma fresta, seguram a sujeira junto dela."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        a, b = Vector(minimo), Vector(maximo)
        for v in bm.verts:
            v.co = Vector(a[i] + (v.co[i] + 0.5) * (b[i] - a[i]) for i in range(3))
        if LONGE:
            chanfro, fio, seg = chanfro if chanfro >= LONGE else 0, 0, 1
            fina, media, _ = sorted(range(3), key=lambda i: b[i] - a[i])
            if b[fina] - a[fina] < LONGE and b[media] - a[media] < 0.04:
                # Lâmina de grelha: afina até a borda, porque a face de 1 mm na ponta é que pontilha.
                meio = (a + b) / 2
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=meio, plane_no=[float(i == media) for i in range(3)])
                for v in bm.verts:
                    if abs(v.co[media] - meio[media]) > 1e-6:
                        v.co[fina] = meio[fina]
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        if chanfro:
            chanfro = min(chanfro, 0.45 * min(b - a))
            finas = [e for e in bm.edges if junta and junta(e.verts[0].co, e.verts[1].co)]
            grossas = [e for e in bm.edges if e not in finas]
            if grossas:
                bmesh.ops.bevel(bm, geom=grossas, offset=chanfro, segments=seg, profile=0.5, affect="EDGES")
            vivas = [e for e in bm.edges if e.calc_face_angle(0) > 0.8]
            if finas and fio:
                bmesh.ops.bevel(bm, geom=vivas, offset=fio, segments=1, profile=0.5, affect="EDGES")
        planos = [(eixo, a[eixo] + (b[eixo] - a[eixo]) * i / n) for eixo, n in enumerate(divisoes) for i in range(1, n)]
        for eixo, valor in planos + [c for c in cortes if a[c[0]] < c[1] < b[c[0]]]:
            ponto = a.copy()
            ponto[eixo] = valor
            corte = Vector((0, 0, 0))
            corte[eixo] = 1
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=ponto, plane_no=corte)
        self.juntar(bm, material, matriz, desgaste, 0.0, veio, False)

    def pilha(self, contorno, perfil, material, *, anel=False, matriz=VERTICAL, desgaste=None, emissao=0.0, tinta=None, espelho=False, enxugar=True):
        """Empilha contornos: `perfil` é uma lista de (recuo, altura). Com `anel`, o perfil fecha em si mesmo.
        `espelho` faz a textura ir e voltar na volta do contorno: some a emenda em peça vista muito de perto.
        `enxugar` falso guarda o perfil inteiro no nível de detalhe."""
        perfil = enxuto(perfil, anel) if enxugar else perfil
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        camadas = [[bm.verts.new((x, y, h)) for x, y in contorno(d)] for d, h in perfil]
        n = len(camadas[0])
        base = contorno(0)
        passo = [0.0]
        for i in range(n):
            passo.append(passo[-1] + math.dist(base[i], base[(i + 1) % n]))
        if espelho:
            passo = [min(p, passo[-1] - p) for p in passo]
        altura = [0.0]
        for (d1, h1), (d2, h2) in zip(perfil, perfil[1:] + perfil[:1]):
            altura.append(altura[-1] + math.hypot(d2 - d1, h2 - h1))
        pares = len(camadas) if anel else len(camadas) - 1
        for k in range(pares):
            c1, c2 = camadas[k], camadas[(k + 1) % len(camadas)]
            for i in range(n):
                j = (i + 1) % n
                f = bm.faces.new((c1[i], c1[j], c2[j], c2[i]))
                for lp, u, v in zip(f.loops, (passo[i], passo[i + 1], passo[i + 1], passo[i]),
                                    (altura[k], altura[k], altura[k + 1], altura[k + 1])):
                    lp[uv].uv = (v, u) if material == "jacaranda_verniz" else (u, v)
        if not anel:
            tampas = [bm.faces.new(camadas[0][::-1])]
            # A tampa da frente é cortada em faixas, para o desgaste não formar triângulos.
            linhas = {}
            for v in camadas[-1]:
                linhas.setdefault(round(v.co.y, 5), []).append(v)
            linhas = [sorted(linhas[y], key=lambda v: v.co.x) for y in sorted(linhas)]
            tampas += [bm.faces.new(a + b[::-1]) for a, b in zip(linhas, linhas[1:])]
            for f in tampas:
                for lp in f.loops:
                    lp[uv].uv = lp.vert.co.xy
        self.juntar(bm, material, matriz, desgaste, emissao, 2, True, tinta=tinta)

    def tubo(self, caminho, secoes, material, *, lados=20, desgaste=None, emissao=0.0, matriz=VERTICAL, cima=(0, 0, 1)):
        """Varre uma superelipse pelo caminho. Cada seção é (meia largura, meia altura, expoente)."""
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        pontos = [Vector(p) for p in caminho]
        cima = Vector(cima)
        aneis, corrido = [], [0.0]
        for i, p in enumerate(pontos):
            t = (pontos[min(i + 1, len(pontos) - 1)] - pontos[max(i - 1, 0)]).normalized()
            lado = t.cross(cima).normalized()
            alto = lado.cross(t).normalized()
            a, b, e = secoes[i]
            anel = []
            for k in range(lados):
                ang = 2 * math.pi * k / lados
                c, s = math.cos(ang), math.sin(ang)
                anel.append(bm.verts.new(p + lado * a * math.copysign(abs(c) ** (2 / e), c)
                                         + alto * b * math.copysign(abs(s) ** (2 / e), s)))
            aneis.append(anel)
            if i:
                corrido.append(corrido[-1] + (p - pontos[i - 1]).length)
        volta = 2 * math.pi * max(s[0] for s in secoes) / lados
        for i in range(len(aneis) - 1):
            for k in range(lados):
                j = (k + 1) % lados
                f = bm.faces.new((aneis[i][k], aneis[i][j], aneis[i + 1][j], aneis[i + 1][k]))
                for lp, u, v in zip(f.loops, (corrido[i], corrido[i], corrido[i + 1], corrido[i + 1]), (k, k + 1, k + 1, k)):
                    lp[uv].uv = (u, v * volta)
        for tampa in (aneis[0][::-1], aneis[-1]):
            bm.faces.new(tampa)
        self.juntar(bm, material, matriz, desgaste, emissao, 2, True)

    def perfil(self, contorno, x0, x1, material, matriz=VERTICAL, desgaste=None, veio=0, divisoes=1):
        """Estica pelo eixo X um contorno fechado de pontos (y, z), como uma barra laminada."""
        contorno = enxuto(contorno, True)
        bm = bmesh.new()
        aneis = [[bm.verts.new((x0 + (x1 - x0) * i / divisoes, y, z)) for y, z in contorno] for i in range(divisoes + 1)]
        n = len(contorno)
        for a, b in zip(aneis, aneis[1:]):
            for i in range(n):
                bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        for tampa in (aneis[0][::-1], aneis[-1]):
            face = bm.faces.new(tampa)
            face.normal_update()  # sem a normal, um contorno côncavo é fechado pela corda
            bmesh.ops.triangulate(bm, faces=[face])
        self.juntar(bm, material, matriz, desgaste, 0.0, veio, False)

    def almofada(self, minimo, maximo, raio, divisoes, material, forma=None, matriz=VERTICAL, desgaste=None, veio=2, escondida=None,
                 angulos=(45, 22.5, 0)):
        """Caixa macia em grade fina, que aceita deformação. `forma(p, n)` devolve o novo lugar de cada ponto.
        `angulos` são os cortes de meio canto: mais ângulos, canto mais redondo.
        `escondida` é a face (eixo, 0 ou 1) coberta por outra peça: vira um polígono só."""
        a, b = Vector(minimo), Vector(maximo)
        passos = []
        for i in range(3):
            canto = [raio * (1 - math.tan(math.radians(g))) for g in angulos]
            n = divisoes[i]
            miolo = [a[i] + raio + (b[i] - a[i] - 2 * raio) * k / n for k in range(1, n)]
            passos.append([a[i] + c for c in canto] + miolo + [b[i] - c for c in reversed(canto)])
        bm = bmesh.new()
        vertices = {}

        def vertice(p):
            chave = tuple(round(c, 6) for c in p)
            if chave not in vertices:
                nucleo = Vector(min(max(p[i], a[i] + raio), b[i] - raio) for i in range(3))
                normal = (Vector(p) - nucleo).normalized()
                q = nucleo + normal * raio
                vertices[chave] = bm.verts.new(forma(q, normal) if forma else q)
            return vertices[chave]

        for eixo in range(3):
            u, v = [i for i in range(3) if i != eixo]
            for qual, face in enumerate((a[eixo], b[eixo])):
                if escondida == (eixo, qual):
                    pu, pv = passos[u], passos[v]
                    volta = [(c, pv[0]) for c in pu] + [(pu[-1], c) for c in pv[1:]] + [(c, pv[-1]) for c in pu[-2::-1]] + [(pu[0], c) for c in pv[-2:0:-1]]
                    bm.faces.new([vertice([face if i == eixo else cu if i == u else cv for i in range(3)]) for cu, cv in volta])
                    continue
                for u0, u1 in zip(passos[u], passos[u][1:]):
                    for v0, v1 in zip(passos[v], passos[v][1:]):
                        cantos = []
                        for cu, cv in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
                            p = [0, 0, 0]
                            p[eixo], p[u], p[v] = face, cu, cv
                            cantos.append(vertice(p))
                        bm.faces.new(cantos)
        self.juntar(bm, material, matriz, desgaste, 0.0, veio, False)

    def texto(self, linha, altura, material, matriz, *, relevo=0.0003, forma=None, curvas=2, cortes=5, largura=None, colada=False):
        """Letras em Barlow Condensed, centradas, na segunda cor do material. `forma(p)` as dobra sobre a peça.
        `colada` tira o fundo, que ninguém vê; nas letras com até 3 cm, tira também a lateral."""
        fonte = bpy.data.fonts.load(str(FONTE), check_existing=True)
        dados = bpy.data.curves.new("texto", "FONT")
        dados.body, dados.font, dados.align_x, dados.align_y = linha, fonte, "CENTER", "CENTER"
        dados.resolution_u, dados.extrude = curvas, 0.5
        objeto = bpy.data.objects.new("texto", dados)
        malha = objeto.to_mesh()
        bm = bmesh.new()
        bm.from_mesh(malha)
        objeto.to_mesh_clear()
        bpy.data.objects.remove(objeto)
        bpy.data.curves.remove(dados)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        if forma:  # em peça curva, a letra precisa de linhas no meio para acompanhar a superfície
            baixo, alto = min(v.co.y for v in bm.verts), max(v.co.y for v in bm.verts)
            for i in range(1, cortes + 1):
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, baixo + (alto - baixo) * i / (cortes + 1), 0), plane_no=(0, 1, 0))
        if colada:
            bm.normal_update()
            sobra = [f for f in bm.faces if f.normal.z < (0.5 if altura <= 0.03 else -0.5)]
            bmesh.ops.delete(bm, geom=sobra, context="FACES")
        x = [v.co.x for v in bm.verts]
        y = [v.co.y for v in bm.verts]
        escala = altura / (max(y) - min(y))
        if largura:
            escala = min(escala, largura / (max(x) - min(x)))
        meio = (max(y) + min(y)) / 2
        for v in bm.verts:
            p = Vector((v.co.x * escala, (v.co.y - meio) * escala, relevo if v.co.z > 0 else -relevo))
            v.co = forma(p) if forma else p
        self.juntar(bm, material, matriz, None, 0.0, 2, False, tinta=lambda p: 1.0, colada=colada, orientada=True)

    def rebite(self, matriz, raio=0.004, seg=8):
        """Rebite de cabeça redonda do trem. Único: nenhum modelo faz outro."""
        self.pilha(circulo(raio, seg), [(0, -raio * 0.1), (raio * 0.04, raio * 0.22), (raio * 0.34, raio * 0.5), (raio * 0.72, raio * 0.62)],
                   "inox_escovado", matriz=matriz, desgaste=lambda p: 0.15)

    def parafuso(self, matriz, giro=None, seg=9, raio=0.0042, solto=False):
        """Parafuso de fenda do trem, cabeça oval embutida. Único: nenhum modelo faz outro."""
        if LONGE:
            self.sorte.uniform(0, math.pi)  # gasta o mesmo sorteio, para a madeira continuar com o mesmo veio
            return self.pilha(circulo(raio, 8), [(0, -raio * 0.1), (raio * 0.28, raio * 0.36)], "inox_escovado", matriz=matriz, desgaste=lambda p: 0.25)
        bm = bmesh.new()
        alto = raio * 0.36
        cupula = ((raio, -raio * 0.1), (raio * 0.93, alto * 0.4), (raio * 0.75, alto * 0.76), (raio * 0.4, alto))
        if seg < 16:  # nas peças com dezenas de parafusos
            cupula = (cupula[0], (raio * 0.72, alto))
        camadas = [[bm.verts.new((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h))
                    for i in range(seg)]
                   for r, h in cupula]
        for c1, c2 in zip(camadas, camadas[1:]):
            for i in range(seg):
                bm.faces.new((c1[i], c1[(i + 1) % seg], c2[(i + 1) % seg], c2[i]))
        bm.faces.new(camadas[0][::-1])
        bm.faces.new(camadas[-1])
        meia = raio * 0.15
        # Solto, a fenda atravessa a borda; montado, a borda some no rebaixo da chapa.
        margem, piso, fundo_z = (0.999, 0.0, -raio * 0.08) if solto else (0.9, alto * 0.3, -raio * 0.12)
        # O corte do Blender junta pontos a menos de 0,1 mm. Visto solto e de perto, o parafuso é cortado mil vezes maior.
        zoom = 1000 if solto else 1
        bmesh.ops.scale(bm, vec=(zoom,) * 3, verts=bm.verts)
        for y in (-meia, meia):
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, y * zoom, 0), plane_no=(0, 1, 0))
        bmesh.ops.scale(bm, vec=(1 / zoom,) * 3, verts=bm.verts)
        fenda = [f for f in bm.faces if abs(f.calc_center_median().y) < meia * margem and f.calc_center_median().z > piso]
        fundo = bmesh.ops.extrude_face_region(bm, geom=fenda)["geom"]
        bmesh.ops.delete(bm, geom=fenda, context="FACES")
        for v in (g for g in fundo if isinstance(g, bmesh.types.BMVert)):
            v.co.z = fundo_z
        giro = self.sorte.uniform(0, math.pi) if giro is None else giro
        # A chave gasta a fenda, e a mão nunca chega ao resto.
        local = matriz @ Matrix.Rotation(giro, 4, "Z")
        centro = local.translation.copy()
        eixo = (local.to_3x3() @ Vector((0, 0, 1))).normalized()
        self.juntar(bm, "inox_escovado", local, lambda p: 0.6 if (p - centro).length < raio * 0.6 else 0.25, 0.0, 2, False,
                    fresta=lambda p: 0.85 if abs((p - centro).dot(eixo) - fundo_z) < 1e-5 else 0.0)


def _ilhas(bm):
    """Conjuntos de vértices ligados entre si."""
    ilhas, vistos = [], set()
    for v in bm.verts:
        if v not in vistos:
            ilha, fila = {v}, [v]
            while fila:
                for e in fila.pop().link_edges:
                    for o in e.verts:
                        if o not in ilha:
                            ilha.add(o)
                            fila.append(o)
            vistos |= ilha
            ilhas.append(ilha)
    return ilhas


def quebrar(malha, sementes, onda=0.0035):
    """Corta a peça em cacos fechados, um para cada semente, com o miolo fosco à mostra.
    O espaço é entortado antes do corte e desentortado depois: a fratura sai curva, e os cacos se encaixam."""
    def entorta(p):
        return p + noise.noise_vector(p * 38) * onda

    def desentorta(q):
        p = q.copy()
        for _ in range(12):
            p = q - noise.noise_vector(p * 38) * onda
        return p

    noise.seed_set(7)  # sem isto, `noise_vector` muda com o relógio
    sementes = [Vector(s) for s in sementes]
    malha.bm.verts.index_update()
    ilhas = [{v.index for v in ilha} for ilha in _ilhas(malha.bm)]
    cacos, volume = [], 0.0
    for i, centro in enumerate(sementes):
        caco = Malha(f"caco_{i + 1}")
        caco.materiais = list(malha.materiais)
        for ilha in ilhas:
            bm = malha.bm.copy()
            bm.verts.index_update()
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in ilha], context="VERTS")
            miolo = bm.faces.layers.int.new("miolo")
            pintada = bm.faces.layers.int.new("pintada")
            cor = bm.verts.layers.float_color["peso"]
            for f in bm.faces:
                f[pintada] = all(v[cor][3] < 0.5 for v in f.verts)
            for v in bm.verts:
                v.co = entorta(v.co) * 1000  # o corte junta pontos a menos de 0,1 mm
            for outro in sementes[:i] + sementes[i + 1:]:
                lado = (outro - centro).normalized()
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(outro + centro) * 500, plane_no=lado, clear_outer=True)
                borda = [e for e in bm.edges if len(e.link_faces) == 1]
                if borda:
                    for f in bmesh.ops.triangle_fill(bm, use_beauty=True, edges=borda, normal=lado)["geom"]:
                        if isinstance(f, bmesh.types.BMFace):
                            f[miolo], f[pintada] = 1, 0
                            f.normal_update()
                            if f.normal.dot(lado) < 0:
                                f.normal_flip()
            for v in bm.verts:
                v.co = desentorta(v.co / 1000)
            # Farelo que sobrou longe do caco flutuaria preso a ele. As letras são finas, mas ficam.
            for pedaco in _ilhas(bm):
                faces = [f for f in bm.faces if f.verts[0] in pedaco]  # em ordem fixa, para o arquivo sair idêntico
                cheio = sum(a.co.dot(b.co.cross(c.co)) for f in faces for a, b, c in [(f.verts[0], f.verts[i], f.verts[i + 1]) for i in range(1, len(f.verts) - 1)]) / 6
                if abs(cheio) < 2e-8 and not any(f[pintada] for f in faces):
                    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v in pedaco], context="VERTS")
            bm.normal_update()
            volume += bm.calc_volume(signed=True) if bm.faces else 0
            cor, uv = bm.verts.layers.float_color["peso"], bm.loops.layers.uv["UVMap"]
            novos = {}
            for f in bm.faces:
                cantos = []
                for v in f.verts:
                    chave = (v, f[miolo])  # a quina da fratura é viva
                    if chave not in novos:
                        novos[chave] = caco.bm.verts.new(v.co)
                        novos[chave][caco.cor] = (0.62, 1, 0, 1) if f[miolo] else (*v[cor][:3], 0.0 if any(o[pintada] for o in v.link_faces) else 1.0)
                    cantos.append(novos[chave])
                nova = caco.bm.faces.new(cantos)
                nova.smooth = not f[miolo]
                for a, b in zip(f.loops, nova.loops):
                    b[caco.uv].uv = Malha._projetar(a.vert.co, f.normal, 2) if f[miolo] else a[uv].uv
            bm.free()
        assert caco.bm.verts, f"a semente {i + 1} não pegou nenhum pedaço"
        caco.origem = sum((v.co for v in caco.bm.verts), Vector()) / len(caco.bm.verts)
        cacos.append(caco)
    malha.bm.normal_update()
    inteiro = malha.bm.calc_volume(signed=True)
    assert abs(volume - inteiro) < 0.03 * inteiro, f"os cacos somam {volume * 1e6:.2f} cm³, a peça inteira tem {inteiro * 1e6:.2f}"
    return cacos


def _abertura(malhas, alcance=0.05, raios=20):
    """Escreve no peso G quanto cada vértice enxerga o lado de fora."""
    vertices, faces = [], []
    for m in malhas:
        base = len(vertices)
        m.bm.verts.index_update()
        vertices += [v.co.copy() for v in m.bm.verts]
        faces += [[base + v.index for v in f.verts] for f in m.bm.faces]
    arvore = BVHTree.FromPolygons(vertices, faces)
    dourado = math.pi * (3 - math.sqrt(5))
    leque = [Vector((math.sqrt(1 - z * z) * math.cos(i * dourado), math.sqrt(1 - z * z) * math.sin(i * dourado), z))
             for i in range(raios) for z in [1 - (i + 0.5) / raios * 0.95]]
    for m in malhas:
        m.bm.normal_update()
        for v in m.bm.verts:
            giro = v.normal.to_track_quat("Z", "Y")
            inicio = v.co + v.normal * 0.0006
            livre = 0.0
            for r in leque:
                distancia = arvore.ray_cast(inicio, giro @ r, alcance)[3]
                livre += 1.0 if distancia is None else distancia / alcance
            r, _, b, a = v[m.cor]
            v[m.cor] = (r, livre / raios * (1 - v[m.fresta]), b, a)


def exportar(saida, malhas, medida, limite=padroes.TRIANGULOS_OBJETO, encaixes=(), separadas=False):
    """Valida e grava o .glb. `medida` é o tamanho esperado (x, y, z), conferido a 1 mm.
    `encaixes` são pontos (nome, malha, posição) onde a cena da Godot prende outra peça.
    `separadas` calcula as frestas de cada malha sozinha, como cacos espalhados pelo chão."""
    for grupo in [[m] for m in malhas] if separadas else [malhas]:
        _abertura(grupo)
    cantos = [v.co for m in malhas for v in m.bm.verts]
    real = [max(c[i] for c in cantos) - min(c[i] for c in cantos) for i in range(3)]
    assert all(abs(r - e) < max(0.001, LONGE) for r, e in zip(real, medida)), f"medida {[round(r, 4) for r in real]}, esperada {medida}"

    selecionados, ativo = bpy.context.selected_objects, bpy.context.view_layer.objects.active
    for o in selecionados:
        o.select_set(False)
    objetos, triangulos = {}, 0
    for m in malhas:
        bmesh.ops.triangulate(m.bm, faces=[f for f in m.bm.faces if len(f.verts) > 4])
        triangulos += sum(len(f.verts) - 2 for f in m.bm.faces)
        m.bm.transform(Matrix.Translation(-m.origem))
        for e in m.bm.edges:
            e.smooth = e.calc_face_angle(0) < math.radians(50)
        dados = bpy.data.meshes.new(m.nome)
        m.bm.to_mesh(dados)
        m.bm.free()
        dados.color_attributes.render_color_index = 0  # é este o índice que o exportador lê
        for nome in m.materiais:
            dados.materials.append(bpy.data.materials.get(nome) or bpy.data.materials.new(nome))
        o = objetos[m.nome] = bpy.data.objects.new(m.nome, dados)
        o.location = m.origem
        if m.pai:
            o.parent = objetos[m.pai.nome]
            o.location = m.origem - m.pai.origem
        bpy.context.scene.collection.objects.link(o)
        normais = o.modifiers.new("normais", "WEIGHTED_NORMAL")
        normais.weight, normais.keep_sharp = 80, True
        o.select_set(True)
    for nome, m, posicao in encaixes:
        o = objetos[nome] = bpy.data.objects.new(nome, None)
        o.parent, o.location = objetos[m.nome], Vector(posicao) - m.origem
        bpy.context.scene.collection.objects.link(o)
        o.select_set(True)
    assert LONGE or limite[0] <= triangulos <= limite[1], f"{triangulos} triângulos, limite {limite}"
    bpy.ops.export_scene.gltf(filepath=str(saida), export_format="GLB", use_selection=True, export_apply=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False)
    print(f"{saida}: {triangulos} triângulos, {[round(r, 3) for r in real]} m")

    # Pelo conector, a cena aberta é do Arthur: sai só o que este script criou.
    for o in objetos.values():
        if o.data:
            bpy.data.meshes.remove(o.data)
        else:
            bpy.data.objects.remove(o)
    for nome in padroes.MATERIAIS:
        if (material := bpy.data.materials.get(nome)) and not material.users:
            bpy.data.materials.remove(material)
    for o in selecionados:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ativo
