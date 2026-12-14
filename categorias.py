r"""
Margem estimada por categoria (pedido do Edmar em 05/12/2026). A tabela abre com esta margem e o supervisor pode
trocar. Categoria pelo nome do produto (o relatório de preços não traz o departamento). A ordem das regras importa:
a primeira que casar vale.

Margens do Edmar: corte de frango 10% · batata 13% · industrializado (Friato ou outro, bacon e defumados) 18% ·
bovino 6% · suíno 10% · laticínios 12% · vegetais e alho 15% · pururuca 20%.
Categoria com margem None = ainda não definida pelo Edmar (a tabela abre em branco).
"""

import re
import unicodedata

MARGENS = {
    'Corte de frango': 10.0,
    'Batata': 13.0,
    'Industrializado': 18.0,
    'Bovino': 6.0,
    'Suíno': 10.0,
    'Laticínios': 12.0,
    'Vegetais e alho': 15.0,
    'Pururuca': 20.0,
}

REGRAS = [  # (categoria, regex sobre o nome sem acento, maiúsculo)
    ('Batata', r'^BATATA'),
    ('Pururuca', r'PURURUCA'),
    ('Laticínios', r'QUEIJO MUSSA|QUEIJO COALHO|MANTEIGA|REQUEIJAO'),
    ('Vegetais e alho', r'BROCOLIS|ERVILHA|COUVE|SELETA|^ALHO'),
    ('Industrializado', r'EMPANAD|APRESUNTADO|FRIATITOS|HAMBURGUER|LANCHE DE FRANGO|LINGUICA|MORTADELA|PRESUNTO|'
                        r'SALAME|SALSICHA|STEAK|TIRINHAS|KIT FEIJOADA|ALMONDEGA|^PAO |PAIO'),
    ('Industrializado', r'BACON|DEFUMAD|PETISCO DE COSTELA'),  # bacon e defumados = industrializado (Edmar, 05/12)
    ('Bovino', r'\bBOV|BOI BRASIL|BANANINHA|CONTRA FILE|COXAO|CUPIM|FRALDINHA|PLENA|VALENCIO|RABADA|'
               r'CARNE MOIDA|SAO PAULO|CHULET'),
    ('Corte de frango', r'FRANGO|\bASA\b|COXA|SOBRECOXA|PEITO|SASSAMI|CARCA|CORACAO|MOELA|GALINHA|PASSARINHO|'
                        r'MEIO DA ASA|PES DE'),
    ('Suíno', r'SUIN|BISTECA|CARRE|COPA LOMBO|LOMBO|PERNIL|COSTELA|BARRIGA|PICANHA|ORELHA|RABO|\bPE SALG|'
              r'MIGNOM|PALETA'),
]


def sem_acento(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper()


def categoria_antiga(nome):
    n = sem_acento(nome)
    for cat, rx in REGRAS:
        if re.search(rx, n):
            return cat
    return 'Outros'




# --- 14/12/2026 (Edmar): departamentos de verdade, como no relatório 1464 (Por Departamento / Seção / Produto) ---
# O PDF "departamento.seçao.produto" (vendas de dezembro) diz a qual departamento cada código pertence
# (depto_produtos.json: código -> nº do departamento). Produto sem venda no PDF cai nas regras por nome abaixo.
# Pururuca deixou de existir como departamento (pedido do Edmar).
import json
import os

DEPTOS = {
    1: 'Frangos inteiros Friato', 2: 'Cortes de frango Friato', 3: 'Industrializados Friato',
    4: 'Industrializados diversos', 6: 'Termoprocessados Friato', 8: 'Bovinos', 10: 'Suínos',
    11: 'Batatas cong.', 12: 'Laticínios', 13: 'Frangos inteiros outros', 14: 'Vegetais', 15: 'Pães / Massas',
}
ORDEM = [DEPTOS[k] for k in (2, 1, 13, 3, 4, 6, 10, 8, 11, 12, 14, 15)]

# Margem estimada por departamento (o supervisor pode trocar). Frangos inteiros, termoprocessados e pães/massas
# herdaram a margem da família (frango 10 / industrializado 18): confirmar com o Edmar.
MARGENS_DEPTO = {
    'Cortes de frango Friato': 10.0, 'Frangos inteiros Friato': 10.0, 'Frangos inteiros outros': 10.0,
    'Industrializados Friato': 18.0, 'Industrializados diversos': 18.0, 'Termoprocessados Friato': 18.0,
    'Bovinos': 6.0, 'Suínos': 10.0, 'Batatas cong.': 13.0, 'Laticínios': 12.0, 'Vegetais': 15.0, 'Pães / Massas': 18.0,
}

_MAPA = {}
_arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'depto_produtos.json')
if os.path.exists(_arq):
    with open(_arq, encoding='utf-8') as _f:
        _MAPA = {int(k): v for k, v in json.load(_f).items()}

_ANTIGA_PARA_DEPTO = {'Batata': 11, 'Bovino': 8, 'Suíno': 10, 'Laticínios': 12, 'Vegetais e alho': 14, 'Pururuca': 4}


def categoria(nome, codigo=None):
    if codigo is not None and int(codigo) in _MAPA:
        return DEPTOS[_MAPA[int(codigo)]]
    antiga = categoria_antiga(nome)
    n = sem_acento(nome)
    if antiga == 'Corte de frango':
        if re.search(r'GALINHA', n):
            return DEPTOS[13]
        if re.search(r'FRANGO (RESFRIADO|INTEIRO)', n):
            return DEPTOS[1]
        return DEPTOS[2]
    if antiga == 'Industrializado':
        return DEPTOS[3] if 'FRIATO' in n else DEPTOS[4]
    if antiga in _ANTIGA_PARA_DEPTO:
        return DEPTOS[_ANTIGA_PARA_DEPTO[antiga]]
    return 'Outros'


def margem(cat):
    return MARGENS_DEPTO.get(cat)
