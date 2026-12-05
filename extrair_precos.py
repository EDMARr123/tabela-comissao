r"""
Tabela Conta Corrente (pedido do Edmar em 05/12/2026): lê o "Relatório de Preço por Produto/Região" (PDF do Winthor,
Downloads\relatorio_de_precos.pdf) e grava dados_cc.json com código, produto, peso da caixa e o preço do quilo da
1ª faixa (coluna "Valor 1"). Produto sem preço na faixa 1 fica de fora.

Layout conferido em 05/12/2026 (posição x do fim de cada número, em pontos): Valor 1 termina em ~360, Valor 2 ~394,
Valor 3 ~428, Valor 4 ~462, Valor 5 ~496, Valor 6 ~530, Valor 7 ~564. Código à esquerda de x=80, produto de 80 a 255,
embalagem (peso da caixa) de 255 a 295.

Uso:  python extrair_precos.py [caminho do PDF]
"""

import json
import os
import re
import sys
from collections import defaultdict

import pymupdf

PASTA_BASE = os.path.dirname(os.path.abspath(__file__))
PDF_PADRAO = os.path.join(os.path.expanduser("~"), "Downloads", "relatorio_de_precos.pdf")
SAIDA = os.path.join(PASTA_BASE, "dados_cc.json")


def num(txt):
    return float(txt.replace(".", "").replace(",", "."))


def extrair(caminho):
    doc = pymupdf.open(caminho)
    produtos, emitido, regiao = [], "", ""
    for pag in doc:
        txt = pag.get_text()
        m = re.search(r"(\d{2}/\d{2}/\d{4}) \d{2}:\d{2}:\d{2}", txt)
        if m:
            emitido = m.group(1)
        if not regiao and "ESTADO DE GOI" in txt:
            regiao = "Goiás Capital" if "CAPITAL" in txt else "Goiás"
        linhas = defaultdict(list)
        for x0, y0, x1, y1, w, *_ in pag.get_text("words"):
            linhas[round(y0)].append((x0, x1, w))
        for y in sorted(linhas):
            ws = sorted(linhas[y])
            cod = [w for x0, x1, w in ws if x1 <= 80 and w.isdigit()]
            nome = [w for x0, x1, w in ws if 80 <= x0 < 255]
            emb = [w for x0, x1, w in ws if 255 <= x0 < 296]
            v1 = [w for x0, x1, w in ws if 340 <= x1 <= 366 and re.fullmatch(r"[\d.]+,\d{2}", w)]
            if not cod or not nome:
                continue
            peso = next((num(w) for w in emb if re.fullmatch(r"[\d.,]+", w)), 0.0)
            if [w.upper() for w in emb[1:2]] == ["G"]:  # "800 G" = 0,8 kg
                peso /= 1000
            if not v1:
                continue  # sem preço na 1ª faixa
            produtos.append({"codigo": int(cod[0]), "produto": " ".join(nome), "peso_caixa": peso,
                             "preco_quilo": num(v1[0])})
    return {"emitido": emitido, "regiao": regiao, "faixa": "Valor 1", "produtos": produtos}


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else PDF_PADRAO
    d = extrair(caminho)
    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(f"{len(d['produtos'])} produtos com preço na 1ª faixa · {d['regiao']} · emitido {d['emitido']} -> {SAIDA}")


if __name__ == "__main__":
    main()
