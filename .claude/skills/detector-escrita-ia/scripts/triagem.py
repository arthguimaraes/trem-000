#!/usr/bin/env python3
"""Triagem automática de sinais de escrita por IA (PT e EN).

Uso:
    python triagem.py arquivo.txt          # lê de arquivo
    cat texto.txt | python triagem.py -    # lê da entrada padrão
    python triagem.py arquivo.txt --json   # saída em JSON

Só encontra sinais *superficiais* (palavras, expressões, marcação). Padrões de
conteúdo (análise superficial, ênfase em legado, ligação vaga etc.) dependem de
leitura e julgamento: use o resultado como ponto de partida, nunca como veredito.
"""
import json
import re
import sys
from collections import defaultdict

# (categoria, força, descrição, regex)  — regex case-insensitive
PADROES = [
    # --- Inequívocos / vazamentos ---
    ("vazamento-chatbot", "inequivoco", "Marcador interno de citação do chatbot",
     r"contentReference\[|oaicite|oai_citation|turn\d+search\d+"),
    ("utm-ia", "forte", "Parâmetro de rastreio de ferramenta de IA em URL",
     r"utm_source=(chatgpt\.com|openai|copilot\.com)|referrer=grok\.com"),
    ("placeholder", "inequivoco", "Marcador/lacuna não preenchida",
     r"\[(nome|inserir|insira|adicione|insert|your|seu|sua|name|data|date)[^\]]{0,40}\]|\((adicione|add|insira|insert)[^)]{0,40}\)|INSERT_[A-Z_]+|\b20\d\d-XX-XX\b|example\.com/\w+"),
    ("colaborativo", "forte", "Fala dirigida ao usuário (resto de conversa)",
     r"\b(espero que (isso )?ajude|i hope this helps|claro!|com certeza!|certainly!|of course!|aqui est[áa] (o|a|um|uma)\b|here is (a|the|an)\b|quer que eu|would you like|posso ajudar com mais|let me know|me avise|you'?re absolutely right|voc[êe] tem toda raz[ãa]o)"),
    ("data-corte", "forte", "Menção a data de corte / identidade de IA",
     r"(as of my last (knowledge|training) update|até minha última atualização|as an ai language model|como (um )?modelo de linguagem)"),

    # --- Ressalvas sobre fontes ---
    ("ressalva-fontes", "forte", "Ressalva sobre disponibilidade/uso das fontes",
     r"(while specific details are (limited|scarce)|not widely (available|documented|disclosed)|based on (the )?available information|in the (provided|available) sources|does not by itself establish|should not be confused with|detalhes espec[íi]ficos s[ãa]o (limitados|escassos)|informa[çc][õo]es (espec[íi]ficas )?(s[ãa]o )?(limitadas|escassas)|n[ãa]o (est[áa] )?amplamente (documentad|divulgad|dispon[íi]ve)|com base nas informa[çc][õo]es dispon[íi]veis|nas fontes (fornecidas|dispon[íi]veis)|por si s[óo],? n[ãa]o (estabelece|comprova|prova)|n[ãa]o deve ser confundid[oa] com|deve ser (tratad|entendid|lid)[oa] como .{1,60} (e n[ãa]o|em vez de|ao inv[ée]s de))"),
    ("ressalva-didatica", "medio", "Aviso didático ('é importante notar')",
     r"(it is important to note|it'?s (important|worth) (to note|noting)|[ée] importante (notar|ressaltar|destacar|lembrar)|vale (a pena )?(ressaltar|destacar|lembrar|notar))"),

    # --- Conteúdo ---
    ("legado-importancia", "medio", "Ênfase em importância/legado/tendências",
     r"(serves as a|stands as a|is a testament|testament to|pivotal (role|moment)|crucial role|vital role|key role|indelible mark|deeply rooted|setting the stage|evolving landscape|focal point|turning point|reflects broader|enduring legacy|desempenha (um )?papel (crucial|fundamental|essencial|vital|central|importante)|papel (crucial|fundamental|vital)|testemunho d[eoa]|marca indel[ée]vel|profundamente enraizad|abre caminho para|ponto de virada|cen[áa]rio em (constante )?evolu[çc][ãa]o|legado duradouro|reflete tend[êe]ncias|tend[êe]ncias mais amplas|ponto focal)"),
    ("moldou-discussoes", "medio", "Diz que o tema moldou discussões/debates",
     r"(shaped (the )?(conversations?|discussions?|debates?)|sparked (debate|discussions?)|moldou (as |o )?(discuss[õo]es|debates?|conversas)|gerou (amplo )?debate|suscitou (debates?|discuss[õo]es|reflex[õo]es))"),
    ("notoriedade-midia", "medio", "Ênfase em cobertura/identificação por fontes",
     r"(independent coverage|media outlets|trade publications|(featured|profiled|cited) in|maintains an? (active|strong) (digital|social media|online) presence|social media presence|(records|databases|listings|filings) (identify|list|describe)|professional profile lists|cobertura (independente|da m[íi]dia)|ve[íi]culos (de imprensa|de m[íi]dia|nacionais|regionais)|publica[çc][õo]es especializadas|presen[çc]a (ativa|forte|digital) nas redes|presen[çc]a digital|mant[ée]m uma presen[çc]a|registros (identificam|listam|descrevem)|perfil profissional (lista|indica))"),
    ("analise-superficial", "forte", "Gerúndio de 'análise' no fim da frase",
     r",\s+(highlighting|underscoring|emphasizing|showcasing|reflecting|symbolizing|ensuring|contributing to|fostering|cultivating|enhancing|solidifying|reinforcing|destacando|ressaltando|evidenciando|refletindo|simbolizando|garantindo|assegurando|contribuindo para|fomentando|promovendo|refor[çc]ando|consolidando|potencializando)\b"),
    ("conexao-vaga", "forte", "Conexão/associação vaga",
     r"\b(associated with|in association with|connected (with|to)|in connection (with|to)|associad[oa]s? (a|ao|à|com)|em conex[ãa]o com|vinculad[oa]s? (a|ao|à))\b"),
    ("atribuicao-vaga", "medio", "Atribuição vaga de opinião",
     r"\b(experts (argue|say|note)|observers have|some critics|industry reports|several (sources|publications)|especialistas (afirmam|apontam|destacam|argumentam)|analistas (afirmam|apontam|destacam)|diversas fontes|cr[íi]ticos (apontam|afirmam)|[ée] amplamente reconhecid)"),
    ("desafios-futuro", "forte", "Fórmula 'apesar de… enfrenta desafios' / perspectivas futuras",
     r"(despite (its|these|their)\b.{0,80}challenges|faces (several|numerous|many) challenges|future (outlook|prospects)|apesar (de seu|de sua|desses|destes|dos)\b.{0,80}desafios|enfrenta (diversos|v[áa]rios|in[úu]meros|alguns) desafios|perspectivas futuras)"),
    ("premios-reconhecimento", "medio", "Seção 'Prêmios e reconhecimento'",
     r"(awards and recognition|pr[êe]mios e reconhecimentos?)"),

    # --- Língua ---
    ("nao-apenas", "medio", "Paralelismo 'não apenas X, mas também Y'",
     r"(not only\b.{1,80}\bbut|it'?s not just\b|n[ãa]o (apenas|s[óo]|somente)\b.{1,80}\b(mas|como) tamb[ée]m|n[ãa]o [ée] (apenas|s[óo])\b.{1,60}[,—–-]\s*[ée]\b)"),
    ("nao-x-mas-y", "medio", "Paralelismo 'não é X, é Y' / 'não se trata de…'",
     r"(it'?s not\b.{1,60}[,;—–]\s*it'?s|n[ãa]o se trata (apenas )?de\b.{1,80}\b(mas|e sim)|n[ãa]o [ée]\b.{1,40}[,;—–]\s*[ée]\b)"),
    ("em-vez-de", "fraco", "Construção 'Y em vez de X'",
     r"\b(rather than|em vez de|ao inv[ée]s de|mais do que simplesmente)\b"),
    ("copula-evitada", "fraco", "Troca de 'é/tem' por 'serve como/conta com'",
     r"\b(serves as|stands as|functions as|operates as|boasts|serve como|atua como|se configura como|se consolida como|figura como|ostenta)\b"),
    ("titulo-nome-proprio", "medio", "Título genérico definido como entidade ('refere-se a')",
     r"^[A-ZÀ-Ú][^.\n]{5,80}\b(refers to|refere-se (a|à|ao|aos|às))\b"),

    # --- Conclusões (histórico, mas ainda comum em PT) ---
    ("resumo-conclusao", "medio", "Fechamento com resumo/conclusão",
     r"(^|\n)\s*(in summary|in conclusion|overall|em suma|em resumo|em conclus[ãa]o|de modo geral|em s[íi]ntese|portanto, fica claro)\b"),
    ("promocional", "medio", "Linguagem promocional/folheto",
     r"\b(nestled|in the heart of|boasts a|groundbreaking|renowned|diverse array|breathtaking|commitment to|localizad[oa] no cora[çc][ãa]o d[eo]|no cora[çc][ãa]o d[eo]|deslumbrante|de tirar o f[ôo]lego|renomad[oa]|inovador[ae]?|rica heran[çc]a|rica tape[çc]aria|compromisso com|ampla gama|vasta gama)\b"),

    # --- Notas de alteração ---
    ("nota-alteracao", "forte", "Nota de edição com fórmula de IA",
     r"(improved (clarity|flow|readability)|refined (the )?tone|encyclopedic (tone|style)|neutral tone|adheres? to (wikipedia'?s? )?(guidelines|policies)|while preserving|preserving the original|addressed reviewer feedback|aprimor(ei|ou|ada|ado) (a )?(clareza|fluidez|legibilidade)|tom (neutro|enciclop[ée]dico)|preservando o (significado|sentido|conte[úu]do) original|mantendo a estrutura|em conformidade com as diretrizes|atendendo ao feedback)"),
    ("atendimento-cliente", "medio", "Tom de atendimento ao cliente em discussão",
     r"(carefully reviewed|apologi[sz]e for any inconvenience|please point them out|revisei cuidadosamente|pe[çc]o desculpas por qualquer (inconveniente|transtorno)|por favor,? (indique|aponte)|ficarei feliz em (ajustar|corrigir))"),

    # --- Formatação ---
    ("markdown-negrito", "medio", "Negrito em Markdown (**…**)", r"\*\*[^*\n]{1,80}\*\*"),
    ("markdown-titulo", "medio", "Título em Markdown (#)", r"(^|\n)#{1,6} \S"),
    ("markdown-link", "medio", "Link em Markdown [texto](url)", r"\[[^\]\n]{1,80}\]\(https?://[^)]+\)"),
    ("divisor", "fraco", "Divisor --- / ----", r"(^|\n)\s*-{3,}\s*(\n|$)"),
    ("bloco-codigo", "forte", "Bloco de código ``` (em texto que não é código)", r"```"),
    ("lista-cabecalho", "medio", "Item de lista com cabeçalho embutido (**Termo:**)",
     r"(^|\n)\s*([-*•]|\d+\.)\s*\*\*[^*\n]{1,60}:?\*\*:?"),
    ("emoji-inicio", "medio", "Emoji no início de título/item",
     r"(^|\n)\s*([-*•#]+\s*)?[\U0001F300-\U0001FAFF☀-➿⭐✅]"),
    ("aspas-curvas", "fraco", "Aspas/apóstrofos curvos", r"[“”‘’]"),
    ("travessao", "fraco", "Travessão (—)", r"—"),
]

# Vocabulário de IA: conta densidade (forte só quando muitas palavras aparecem juntas)
VOCAB_EN = r"\b(additionally|align(s|ed)? with|boasts?|bolstered|crucial|deep dive|delv(e|es|ed|ing)|emphasiz(e|es|ed|ing)|enduring|enhanc(e|es|ed|ing)|foster(s|ed|ing)?|garner(s|ed)?|highlight(s|ed|ing)?|interplay|intricate|intricacies|landscape|meticulous(ly)?|pivotal|robust|showcas(e|es|ed|ing)|tapestry|testament|underscor(e|es|ed|ing)|valuable|vibrant|leverag(e|es|ed|ing)|multifaceted|seamless(ly)?|realm|navigat(e|ing) the)\b"
VOCAB_PT = r"\b(al[ée]m disso|crucial|cruciais|fundamental|fundamentais|essencial|essenciais|robust[oa]s?|vibrantes?|intrincad[oa]s?|meticulos[oa]s?|meticulosamente|aprofundar|mergulh(ar|a|amos) (em|n[oa])|panorama|tape[çc]aria|ressalt(a|am|ar|ando)|sublinh(a|am|ar|ando)|evidenci(a|am|ar|ando)|fomentar|fomentando|potencializ(ar|a|ando)|alavanc(ar|a|ando)|multifacetad[oa]s?|valios[oa]s?|din[âa]mic[oa]s?|not[áa]vel|not[áa]veis|sinergia|jornada|ecossistema|cen[áa]rio|primordial|indispens[áa]vel|inegavelmente|crucialmente)\b"

ORDEM = {"inequivoco": 0, "forte": 1, "medio": 2, "fraco": 3}


def analisar(texto: str):
    achados = defaultdict(list)
    for cat, forca, desc, rx in PADROES:
        flags = re.IGNORECASE | (re.MULTILINE if rx.startswith("^") else 0)
        for m in re.finditer(rx, texto, flags):
            ini = max(0, m.start() - 40)
            fim = min(len(texto), m.end() + 40)
            trecho = texto[ini:fim].replace("\n", " ")
            achados[(cat, forca, desc)].append(trecho)

    palavras = len(re.findall(r"\w+", texto))
    vocab = [m.group(0).lower() for m in re.finditer(VOCAB_EN, texto, re.I)]
    vocab += [m.group(0).lower() for m in re.finditer(VOCAB_PT, texto, re.I)]
    por_mil = (len(vocab) / palavras * 1000) if palavras else 0.0

    frases = [f for f in re.split(r"(?<=[.!?])\s+", texto) if f.strip()]
    tres = sum(1 for f in frases if re.search(r"\b\w+(\s\w+){0,3},\s\w+(\s\w+){0,3},?\s(e|and)\s\w+", f))

    return {
        "palavras": palavras,
        "vocabulario_ia": {
            "ocorrencias": len(vocab),
            "por_mil_palavras": round(por_mil, 1),
            "termos": sorted(set(vocab)),
            "leitura": ("alta" if por_mil >= 15 else "moderada" if por_mil >= 7 else "baixa"),
        },
        "frases_com_enumeracao_tripla": tres,
        "total_frases": len(frases),
        "achados": [
            {"categoria": c, "forca": f, "descricao": d, "ocorrencias": len(t), "exemplos": t[:3]}
            for (c, f, d), t in sorted(achados.items(), key=lambda kv: (ORDEM[kv[0][1]], -len(kv[1])))
        ],
    }


def imprimir(r):
    print(f"Palavras: {r['palavras']}  |  Frases: {r['total_frases']}")
    v = r["vocabulario_ia"]
    print(f"Vocabulário de IA: {v['ocorrencias']} ocorrências ({v['por_mil_palavras']}/mil palavras → densidade {v['leitura']})")
    if v["termos"]:
        print("  termos: " + ", ".join(v["termos"]))
    print(f"Frases com enumeração tripla (possível regra de três): {r['frases_com_enumeracao_tripla']}")
    print()
    if not r["achados"]:
        print("Nenhum padrão superficial encontrado. Ainda assim, leia o texto para os padrões de conteúdo.")
        return
    for a in r["achados"]:
        print(f"[{a['forca'].upper()}] {a['descricao']} ({a['categoria']}) — {a['ocorrencias']}x")
        for e in a["exemplos"]:
            print(f"    …{e}…")
    print("\nLembrete: isto é triagem. Confirme cada achado lendo o contexto; padrões de conteúdo exigem leitura humana.")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or args[0] == "-":
        texto = sys.stdin.read()
    else:
        with open(args[0], encoding="utf-8") as fh:
            texto = fh.read()
    res = analisar(texto)
    if "--json" in sys.argv:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        imprimir(res)
