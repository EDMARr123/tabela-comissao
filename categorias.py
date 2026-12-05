r"""
Margem estimada por categoria (pedido do Edmar em 05/12/2026). A tabela abre com esta margem e o supervisor pode
trocar. Categoria pelo nome do produto (o relatório de preços não traz o departamento). A ordem das regras importa:
a primeira que casar vale.

Margens do Edmar: corte de frango 10% · batata 13% · industrializado (Friato ou outro) 18% · bovino 6% · suíno 10%.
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
    # a definir com o Edmar:
    'Bacon e defumados': None,
    'Laticínios': None,
    'Vegetais e alho': None,
    'Pururuca': None,
}

REGRAS = [  # (categoria, regex sobre o nome sem acento, maiúsculo)
    ('Batata', r'^BATATA'),
    ('Pururuca', r'PURURUCA'),
    ('Laticínios', r'QUEIJO MUSSA|QUEIJO COALHO|MANTEIGA|REQUEIJAO'),
    ('Vegetais e alho', r'BROCOLIS|ERVILHA|COUVE|SELETA|^ALHO'),
    ('Industrializado', r'EMPANAD|APRESUNTADO|FRIATITOS|HAMBURGUER|LANCHE DE FRANGO|LINGUICA|MORTADELA|PRESUNTO|'
                        r'SALAME|SALSICHA|STEAK|TIRINHAS|KIT FEIJOADA|ALMONDEGA|^PAO |PAIO'),
    ('Bacon e defumados', r'BACON|DEFUMAD|PETISCO DE COSTELA'),
    ('Bovino', r'\bBOV|BOI BRASIL|BANANINHA|CONTRA FILE|COXAO|CUPIM|FRALDINHA|PLENA|VALENCIO|RABADA|'
               r'CARNE MOIDA|SAO PAULO|CHULET'),
    ('Corte de frango', r'FRANGO|\bASA\b|COXA|SOBRECOXA|PEITO|SASSAMI|CARCA|CORACAO|MOELA|GALINHA|PASSARINHO|'
                        r'MEIO DA ASA|PES DE'),
    ('Suíno', r'SUIN|BISTECA|CARRE|COPA LOMBO|LOMBO|PERNIL|COSTELA|BARRIGA|PICANHA|ORELHA|RABO|\bPE SALG|'
              r'MIGNOM|PALETA'),
]


def sem_acento(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().upper()


def categoria(nome):
    n = sem_acento(nome)
    for cat, rx in REGRAS:
        if re.search(rx, n):
            return cat
    return 'Outros'


def margem(cat):
    return MARGENS.get(cat)
