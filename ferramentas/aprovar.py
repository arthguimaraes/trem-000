"""Congela modelos aprovados em arte/aprovados/ e anota cada um em arte/manifesto.json.

Só o Arthur roda este comando. Uso: aprovar.py modelo [modelo...]
"""
import hashlib
import json
import struct
import sys

from programas import RAIZ

APROVADOS = RAIZ / "arte" / "aprovados"
MANIFESTO = RAIZ / "arte" / "manifesto.json"
MODELOS = RAIZ / "jogo" / "modelos"
FOLHAS = RAIZ / "capturas" / "etapa1"


def assinatura(arquivo):
    return hashlib.sha256(arquivo.read_bytes()).hexdigest()


def ler(arquivo):
    """Nome, medidas, triângulos, materiais e assinatura, lidos do próprio .glb."""
    dados = arquivo.read_bytes()
    gltf = json.loads(dados[20:20 + struct.unpack("<I", dados[12:16])[0]])
    minimo, maximo, triangulos = [float("inf")] * 3, [float("-inf")] * 3, 0

    def visitar(indice, origem):
        nonlocal triangulos
        no = gltf["nodes"][indice]
        assert not {"rotation", "scale", "matrix"} & set(no), f"{no['name']}: nó girado ou escalado"
        origem = [a + b for a, b in zip(origem, no.get("translation", (0, 0, 0)))]
        for parte in gltf["meshes"][no["mesh"]]["primitives"] if "mesh" in no else []:
            posicao = gltf["accessors"][parte["attributes"]["POSITION"]]
            triangulos += gltf["accessors"][parte["indices"]]["count"] // 3
            for i in range(3):
                minimo[i] = min(minimo[i], origem[i] + posicao["min"][i])
                maximo[i] = max(maximo[i], origem[i] + posicao["max"][i])
        for filho in no.get("children", []):
            visitar(filho, origem)

    for indice in gltf["scenes"][0]["nodes"]:
        visitar(indice, (0, 0, 0))
    return {
        "nome": arquivo.stem,
        "medidas": [round(b - a, 3) for a, b in zip(minimo, maximo)],  # largura, altura e profundidade
        "triangulos": triangulos,
        "materiais": sorted({m["name"] for m in gltf["materials"]}),
        "sha256": assinatura(arquivo),
    }


def conferir():
    """Lista de falhas: aprovado alterado, sumido, sem registro ou diferente do que está no jogo."""
    falhas = []
    registro = {item["nome"]: item["sha256"] for item in json.loads(MANIFESTO.read_text(encoding="utf-8"))}
    for nome, esperada in registro.items():
        for arquivo in (APROVADOS / f"{nome}.glb", MODELOS / f"{nome}.glb"):
            if not arquivo.exists():
                falhas.append(f"{nome}: falta {arquivo.relative_to(RAIZ)}")
            elif assinatura(arquivo) != esperada:
                falhas.append(f"{nome}: {arquivo.relative_to(RAIZ)} mudou depois de aprovado")
    for arquivo in APROVADOS.glob("*.glb"):
        if arquivo.stem not in registro:
            falhas.append(f"{arquivo.name} está em aprovados sem registro no manifesto")
    return falhas


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    nomes = sys.argv[1:]
    faltas = [str(p.relative_to(RAIZ)) for n in nomes for p in (MODELOS / f"{n}.glb", RAIZ / "arte" / "fichas" / f"{n}.md", FOLHAS / f"{n}.png") if not p.exists()]
    if not nomes or faltas:
        print("Uso: aprovar.py modelo [modelo...]" if not nomes else "Nada foi aprovado. Falta: " + ", ".join(faltas))
        return 1
    novos = {n: ler(MODELOS / f"{n}.glb") for n in nomes}
    itens = {item["nome"]: item for item in json.loads(MANIFESTO.read_text(encoding="utf-8"))} | novos
    APROVADOS.mkdir(exist_ok=True)
    for nome in nomes:
        for origem in (MODELOS / f"{nome}.glb", FOLHAS / f"{nome}.png"):
            (APROVADOS / origem.name).write_bytes(origem.read_bytes())
    MANIFESTO.write_text(json.dumps([itens[n] for n in sorted(itens)], ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Aprovados: " + ", ".join(nomes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
