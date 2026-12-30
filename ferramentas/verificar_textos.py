"""Procura marcas de texto genérico nas falas e documentos do jogo.

Lê todos os .json de jogo/textos/ e analisa os campos "texto".
Termina com código 1 se houver erro. Avisos não bloqueiam.
Uma exceção consciente leva "excecao": "motivo" no mesmo objeto.
"""
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "jogo" / "textos"

ERROS = {
    "não apenas X, mas Y": r"\bnão (apenas|só|somente|é apenas|é só)\b[^.?!]*\b(mas|é)\b",
    "travessão no meio da fala": r"\S\s*[—–]\s*\S",
    "verbo inflado": r"\b(serve como|atua como|representa um|se configura como|desempenha um papel)\b",
    "importância declarada": r"\b(crucial|fundamental|testemunho de|marca indelével|ponto de virada)\b",
    "gerúndio interpretativo": r",\s*(revelando|destacando|ressaltando|refletindo|evidenciando|simbolizando|garantindo)\b",
    "clichê": r"\b(tapeçaria|nem tudo é o que parece|a verdade (está|sempre)|ecos do passado|sussurros? d[oae])\b",
    "lacuna não preenchida": r"\[[^\]]*\]|\b(TODO|lorem ipsum|XXX)\b",
}
AVISOS = {
    "possível lista automática de três": r"\b\w+, \w+ e \w+\b",
    "reticências": r"\.\.\.|…",
}
MAX_FRASES = 2


def objetos(no):
    """Percorre o JSON e devolve cada objeto que tenha um campo "texto"."""
    if isinstance(no, dict):
        if isinstance(no.get("texto"), str):
            yield no
        for valor in no.values():
            yield from objetos(valor)
    elif isinstance(no, list):
        for item in no:
            yield from objetos(item)


def analisar(obj):
    texto = obj["texto"]
    if obj.get("excecao"):
        return [], []
    erros = [nome for nome, padrao in ERROS.items() if re.search(padrao, texto, re.I)]
    avisos = [nome for nome, padrao in AVISOS.items() if re.search(padrao, texto, re.I)]
    frases = [f for f in re.split(r"[.?!…]+", texto) if f.strip()]
    if "personagem" in obj and len(frases) > MAX_FRASES:
        avisos.append(f"fala com {len(frases)} frases")
    return erros, avisos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    total = falhas = 0
    for arquivo in sorted(PASTA.rglob("*.json")):
        try:
            dados = json.loads(arquivo.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as erro:
            print(f"ERRO  {arquivo.name}: JSON inválido, linha {erro.lineno}")
            falhas += 1
            continue
        for obj in objetos(dados):
            total += 1
            erros, avisos = analisar(obj)
            local = f"{arquivo.name} [{obj.get('id', 'sem id')}]"
            for item in erros:
                print(f"ERRO  {local}: {item}\n      {obj['texto']}")
            for item in avisos:
                print(f"aviso {local}: {item}\n      {obj['texto']}")
            falhas += len(erros)
    print(f"{total} textos lidos, {falhas} erro(s).")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
