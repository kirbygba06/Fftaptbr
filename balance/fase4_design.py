# -*- coding: utf-8 -*-
"""Fase 4 (plano A): classes novas com ID próprio, sem tirar nenhuma classe do jogo.
Corrige a Fase 3: as vagas de Ilusionista (Humano e Nu Mou), Maga Branca Viera, Arqueira Viera e Mago Temporal Moogle voltam a ser
as classes originais. As classes novas ganham índices 116+ na tabela de classes movida e habilidades em posições novas no fim da
lista de cada raça. Ganchos em código: tools/asm_hooks.py.

Limite do save: cada unidade guarda 1 byte de AP por posição da lista da raça, nas posições 0 a 143 (+0x40..+0xCF do registro
da unidade; de +0xD0 em diante ficam campos de batalha e contadores). A lista humana já ocupa 1 a 141 e sobram as posições
142 e 143. As posições 144-147 são virtuais (tools/asm_hooks.py): guardam o AP em posições que nenhuma classe de clã usa
(0, 103, 104 e 141). Por isso o Cavaleiro Negro tem 6 habilidades. As outras raças têm 51 a 69 posições livres."""
import copy
import fase3_design as F3

FX = dict(F3.FX)
FX.update({
    'BLIND': (87, 'SType, Default, Inflict Blind'),
    'IMMO_D': (72, 'SType, Default, Eff1Dep: Inflict Immobilize'),
})
sk = F3.sk
GOLPE = F3.GOLPE
_by = {c['key']: c for c in F3.CLASSES}


def from_f3(key, **over):
    c = copy.deepcopy(_by[key]); c.update(over); return c


DK_KIT = [s for s in _by['cng']['kit'] if s['pt'] not in ('Terror', 'Golpe Brutal')]     # 6 de 8 (Terror e Golpe Brutal ficam de fora)

CLASSES = [
    # index: posição na tabela de classes movida (ID = index - 1); pos0: primeira posição nova na lista da raça
    from_f3('cng', index=116, pos0=142, kit=DK_KIT, equip_from=2, stats_from=2,
            role='Dano com risco (6 habilidades: é o espaço que o save do Humano tem)'),
    from_f3('eru', index=117, pos0=95, equip_from=26, stats_from=26),
    from_f3('sac', index=118, pos0=88, equip_from=42, stats_from=42),
    from_f3('vrd', index=119, pos0=85, equip_from=30, stats_from=30, base=30),
    from_f3('lar', index=120, pos0=94, equip_from=27, stats_from=27, role='Golpes com status (a Arqueira continua na Viera)'),
    dict(key='trp', index=121, pos0=77, race=2, pt='Trapaceiro', abbr='TRP', base=12, palette=0x12, equip_from=12, stats_from=12,
         stat_mods=dict(mov=5), affinity=('Água', 'Trevas'), req=[(12, 2)], set_name='Trapaças',
         role='Controle e sujeira (o Bangaa não tinha)', desc='Lutador sujo que\nengana e atrapalha.',
         set_desc='Golpes baixos e\ntruques do Trapaceiro.',
         kit=[
             sk('Areia nos Olhos', 'Joga areia: cega as\nunidades da área.', 32, ['BLIND'], mp=8),
             sk('Rasteira', 'Golpe que derruba e\nimobiliza o alvo.', GOLPE, ['DMG', 'IMMO_D']),
             sk('Gás Fétido', 'Envenena as unidades\nda área.', 64, None, mp=8),
             sk('Berro', 'Deixa lentas as\nunidades da área.', 35, None, mp=12),
             sk('Golpe Baixo', 'Golpe que impede o\nalvo de agir.', GOLPE, ['DMG', 'DISABLE_D'], mp=6),
             sk('Saque', 'Golpe que rouba gil\ndo alvo.', 81, None),
             sk('Truque Sujo', 'Golpe que confunde\no alvo.', GOLPE, ['DMG', 'CONFUSE_D'], mp=6),
             sk('Provocação', 'Enfurece o alvo\n(Fúria).', 82, None),
         ]),
]
for c in CLASSES:
    c.setdefault('stat_mods', {})
    if c['key'] == 'sac': c['stat_mods'] = {}

AP_TIERS = [10, 10, 20, 20, 20, 30, 30, 30, 30]          # AP/10 por posição, na ordem do kit
# nomes (tabela de nomes; descrição de classe = banco 0x540368, índice nome - 1): entradas sem uso por classe ou item
NAME_IDX = {'cng': 91, 'eru': 79, 'sac': 81, 'vrd': 82, 'lar': 123, 'trp': 80}
RACE_OF = {'cng': 1, 'eru': 3, 'sac': 5, 'vrd': 4, 'lar': 4, 'trp': 2}
DESC_FIX = {k: v for k, v in F3.DESC_FIX.items() if k in (38, 10)}   # Paladino e Defensor (Fase 2)
