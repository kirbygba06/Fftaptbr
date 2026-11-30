# -*- coding: utf-8 -*-
"""Fase 3 do plano de expansão: 5 classes novas pelo plano B (decisão G1 da Fase 1), só com dados, sobre a ROM da Fase 2.
Cada classe nova ocupa o slot de uma classe repetida entre raças e herda dele: o ID, a faixa na lista de habilidades da raça
(as posições que os itens ensinam) e o custo de AP de cada posição. Recebe nome, descrição, conjunto de comando, atributos,
visual (sprite/paleta da classe base), equipamento, afinidade, requisito e habilidades novas (IDs próprios).
Fonte única: tools/fase3.py (ROM), tools/make_fase3.py (textos da tradução), balance/exp14_fase3.py (simulador), notas."""
ELEM_ID = {'-': 0, 'Fogo': 1, 'Vento': 2, 'Terra': 3, 'Água': 4, 'Gelo': 5, 'Raio': 6, 'Sagrado': 7, 'Trevas': 8}

# efeitos (ID na ROM, texto do simulador); todos já usados por habilidades do jogo
FX = {
    'DMG': (63, 'AType, Default, 100% Damage'),
    'BEAT': (66, 'AType, Default, 200% Damage, 0.5x Hit Rate'),
    'DMGCAP': (64, "AType, Default, 100% Damage, capped to Target's Max HP"),
    'D200': (197, 'AType, Default, 200% Damage'),
    'DRAIN': (24, '100%H, Self, Eff1Dep: Heal Eff1 Damage'),
    'RECOIL': (21, '100%H, Self, Eff1Dep: [Eff1 Damage / 4] Damage'),
    'MPDMG': (35, "AType, Default, 100% Damage to MP, capped to Target's MP"),
    'BLIND_D': (85, 'SType, Default, Eff1Dep: Inflict Blind'),
    'SLOW_D': (103, 'SType, Default, Eff1Dep: Inflict Slow'),
    'SILENCE_D': (110, 'SType, Default, Eff1Dep: Inflict Silence'),
    'POISON_D': (124, 'SType, Default, Eff1Dep: Inflict Poison'),
    'DELAY_D': (27, '100%H, Default, Eff1Dep: Delay Unit'),
    'DISABLE_D': (68, 'SType, Default, Eff1Dep: Inflict Disable'),
    'CONFUSE_D': (93, 'SType, Default, Eff1Dep: Inflict Confusion'),
    'DOOM_D': (171, 'SType, NonUndead, Eff1Dep: Inflict Doom'),
    'MPOWDOWN_D': (136, '100%H, Default, Eff1Dep: Inflict MPow DOWN'),
    'DISPEL': (106, '100%H, Default, Dispel'),
    'BOOST': (131, '100%H, Default, Inflict Boost'),
    'SPDDOWN_SELF': (22, '100%H, Self, Inflict Speed DOWN'),
    'PROTECT': (78, '100%H, Default, Inflict Protect'),
    'SHELL': (45, '100%H, Default, Inflict Shell'),
    'HASTE': (105, '100%H, Default, Inflict Haste'),
    'SLOW': (104, 'SType, Default, Inflict Slow'),
    'SLEEP': (97, 'SType, Default, Inflict Sleep'),
    'SILENCE': (111, 'SType, Default, Inflict Silence'),
    'POISON': (125, 'SType, Default, Inflict Poison'),
    'ESUNA': (38, '100%H, Default, Esuna'),
    'REGEN': (165, '100%H, NonUndead, Inflict Regen'),
    'MP80': (36, '100%H, Default, Heal 80 MP'),
    'WATKDOWN': (130, 'SType, Default, Inflict WAtk DOWN'),
    'ALLUP': (30, '100%H, Default, Inflict WAtk UP/WDef UP/MPow UP/MRes UP'),
}
# templates (ID da habilidade copiada: alvo, flags, IA, área, alcance, animação, mensagem de batalha)
GOLPE = 79        # Golpe Seco (v2): golpe com a arma, animação que mostra o 2º efeito (0x89)

# Paleta (+0x0B): vale só o índice baixo; a cor real da unidade = paleta da classe + variação da unidade (0-2 nos recrutas,
# 3 nos personagens da história, ex.: Marche). Testado no mGBA: o sprite do Paladino aceita 0-6, Sábio/Animista/Maga Branca Viera 0-5,
# Esgrimista só 0-2 (o resto sai fantasma). Por isso: Cav. Negro base 3 (3-6, escuras), Erudito/Sacerdote/Mago Verde base 2 (2-5),
# Lâmina Arcana fica com a paleta do Esgrimista.
# eff=None: mantém os efeitos do template (cópia com nome novo); sim: só o que difere do template no simulador
def sk(pt, desc, t, eff=None, anim=None, elem=None, sim=None, **rom):
    return dict(pt=pt, desc=desc, t=t, eff=eff, anim=anim, elem=elem, rom=rom, sim=sim or {})

CLASSES = [
 dict(key='cng', slot=8, race=1, pt='Cav. Negro', abbr='CNG', base=2, palette=0x13, equip_from=2, stats_from=2,
      stat_mods=dict(g_atk=+0.8, g_def=-0.6, mov=4), affinity=('Sagrado', 'Trevas'),
      req=[(1, 2), (7, 2)], set_name='Trevas', role='Dano com risco: troca HP, defesa e tempo por dano',
      desc='Cavaleiro que troca a\nprópria vida por poder.',
      set_desc='Técnicas sombrias do\nCavaleiro Negro.',
      kit=[
        sk('Golpe Sombrio', 'Golpe de trevas que\nrecupera HP.', GOLPE, ['DMGCAP', 'DRAIN'], anim=0x7a, elem='Trevas'),
        sk('Sacrifício', 'Golpe com dano dobrado.\nPerde 1/4 do dano.', GOLPE, ['D200', 'RECOIL'], anim=0x52),
        sk('Aura Negra', 'Trevas em área que\ncegam os alvos.', 21, ['DMG', 'BLIND_D'], elem='Trevas', power=28, mp=12),
        sk('Lâmina Maldita', 'Golpe que condena o\nalvo (Destino).', 322, ['DMG', 'DOOM_D'], mp=8),
        sk('Pacto Sombrio', 'Reforça o próximo\nataque, mas fica lento.', 94, ['BOOST', 'SPDDOWN_SELF'], anim=0x60, mp=0),
        sk('Terror', 'Golpe que deixa o\nalvo confuso.', GOLPE, ['DMG', 'CONFUSE_D'], mp=6),
        sk('Golpe Brutal', 'Golpe sombrio com dano\ndobrado; erra mais.'.replace(';', ','), GOLPE, ['BEAT'], elem='Trevas'),
        sk('Muralha Negra', 'Dá Proteção e\nBarreira a si mesmo.', 228, None, mp=10),
      ]),
 dict(key='eru', slot=22, race=3, pt='Erudito', abbr='ERU', base=26, palette=0x12, equip_from=26, stats_from=26,
      stat_mods={}, affinity=('Fogo', 'Água'),
      req=[(19, 3), (20, 3)], set_name='Tomos', role='Suporte de grupo: tempo, MP e controle em área',
      desc='Sábio dos tomos: apoia\no grupo inteiro.',
      set_desc='Tomos de magia de\napoio do Erudito.',
      kit=[
        sk('Tomo da Pressa', 'Dá Pressa às unidades\nda área. MP alto.', 35, ['HASTE'], anim=0x2a, mp=30),
        sk('Tomo do Ocaso', 'Deixa lentas as\nunidades da área.', 35, None, mp=14),
        sk('Tomo Arcano', 'Dano mágico em área\nque reduz a magia.', 21, ['DMG', 'MPOWDOWN_D'], power=24, mp=12),
        sk('Restaurar', 'Recupera 80 MP de\num aliado.', 42, ['MP80'], anim=0xfa, mp=0),
        sk('Tomo da Égide', 'Dá Proteção e\nBarreira a um aliado.', 12, None, mp=10),
        sk('Purificar', 'Remove status ruins\nna área.', 4, None, mp=12),
        sk('Tomo do Sono', 'Faz as unidades da\nárea dormirem.', 32, None, mp=12),
        sk('Tomo do Silêncio', 'Silencia as unidades\nda área.', 41, None, mp=10),
      ]),
 dict(key='sac', slot=42, race=5, pt='Sacerdote Mog', abbr='SAC', base=35, palette=0x12, equip_from=None, stats_from=None,
      stat_mods={}, affinity=('Trevas', 'Sagrado'),
      req=[(35, 2)], set_name='Prece Mog', role='Cura (o Moogle não tinha curandeiro)',
      desc='O curandeiro dos\nmoogles, kupo!',
      set_desc='Magias de cura do\nSacerdote Mog.',
      kit=[
        sk('Mog Cura', 'Cura HP na área,\nkupo!', 1, None),
        sk('Mog Curaga', 'Cura muito HP na\nárea, kupo!', 2, None),
        sk('Mog Purifica', 'Remove status ruins\nna área.', 4, None),
        sk('Mog Regen', 'Dá Regen a um\naliado.', 42, ['REGEN'], anim=0x60, mp=10),
        sk('Mog Reerguer', 'Revive um aliado com\num quarto do HP.', 5, None),
        sk('Mog Égide', 'Dá Proteção e\nBarreira a um aliado.', 12, None),
        sk('Mog Reflexo', 'Dá Reflexo a um\naliado.', 36, None),
        sk('Prece', 'Dá Regen às unidades\nda área.', 9, ['REGEN'], mp=16),
      ]),
 dict(key='vrd', slot=30, race=4, pt='Mago Verde', abbr='VRD', base=30, palette=0x02, equip_from=None, stats_from=None,
      stat_mods={}, affinity=('Vento', 'Terra'),
      req=[], set_name='Magia Verde', role='Buffs, debuffs e apoio (cura leve e reviver); classe inicial Viera',
      desc='Magia que fortalece\naliados e enfraquece.',
      set_desc='Magias de reforço e\nenfraquecimento.',
      kit=[   # ordem = posições da Maga Branca Viera (Cura, Cura+, Curaga, Esuna, Vida, Vida Total, Auto-Vida, Barreira, Proteção): AP e item de cada posição
        sk('Cura Verde', 'Cura o HP na área.', 2, None),
        sk('Bênção', 'Dá Regen às unidades\nda área.', 9, ['REGEN'], mp=14),
        sk('Pressa', 'Dá Pressa a um\naliado.', 42, None, mp=20),
        sk('Sono', 'Faz as unidades da\nárea dormirem.', 32, None, mp=10),
        sk('Fortalecer', 'Aumenta ATK, DEF, PM\ne RM na área.', 9, ['ALLUP'], anim=0x10f, mp=18),
        sk('Debilitar', 'Reduz o ATK e a\nmagia na área.', 41, ['WATKDOWN', 'MPOWDOWN_D'], anim=0x12a, mp=12),
        sk('Calar', 'Silencia as unidades\nda área.', 41, None, mp=8),
        sk('Reviver', 'Revive um aliado com\num quarto do HP.', 5, None),
        sk('Proteger', 'Dá Proteção às\nunidades da área.', 9, None),
      ]),
 dict(key='lar', slot=32, race=4, pt='Lâmina Arcana', abbr='LAR', base=27, palette=0x01, equip_from=27, stats_from=27,
      stat_mods={}, affinity=('Gelo', 'Raio'),
      req=[(27, 2)], set_name='Arte Arcana', role='Golpes com status (substitui a Arqueira Viera)',
      desc='Espada encantada que\nfere e enfraquece.',
      set_desc='Golpes encantados da\nLâmina Arcana.',
      kit=[
        sk('Lâmina Muda', 'Golpe que silencia\no alvo.', GOLPE, ['DMG', 'SILENCE_D']),
        sk('Lâmina Lenta', 'Golpe que deixa o\nalvo lento.', GOLPE, ['DMG', 'SLOW_D']),
        sk('Lâmina Cega', 'Golpe que cega o\nalvo.', GOLPE, ['DMG', 'BLIND_D']),
        sk('Lâmina Tóxica', 'Golpe que envenena\no alvo.', GOLPE, ['DMG', 'POISON_D']),
        sk('Corte Atordoa', 'Golpe que atrasa o\nturno do alvo.', GOLPE, ['DMG', 'DELAY_D']),
        sk('Lâmina Inerte', 'Golpe que impede o\nalvo de agir.', GOLPE, ['DMG', 'DISABLE_D'], mp=6),
        sk('Lâmina Confusa', 'Golpe que confunde\no alvo.', GOLPE, ['DMG', 'CONFUSE_D'], mp=6),
        sk('Lâmina Rúnica', 'Golpe que dissipa os\nbônus do alvo.', GOLPE, ['DMG', 'DISPEL']),
      ]),
]

# outras classes cujo requisito aponta para um slot que mudou
REQ_FIX = {34: [(27, 2)]}      # Atiradora: Arqueira Viera x2 -> Esgrimista x2 (a Arqueira Viera virou Lâmina Arcana)
# descrições de classe com requisito desatualizado (Fase 2 mudou Paladino e Defensor para x1; Fase 3 muda a Atiradora)
DESC_FIX = {   # índice no banco 0x540368: (trecho atual, trecho novo)
    38: [('Requisitos:\nHab. A de Soldado x2', 'Requisito:\nHab. A de Soldado x1')],
    10: [('Requisitos:\nHab. A de Guerreiro x2', 'Requisito:\nHab. A de Guerreiro x1')],
    25: [('Hab. A de Arqueiro x2', 'Hab. A de Esgrimista x2')],
}
NAME_IDX = {'cng': 91, 'eru': 17, 'sac': 81, 'vrd': 82, 'lar': 123}   # índices livres da tabela de nomes (ver research/FASE3.md)
SET_REUSE = {}                  # todas as classes ganham conjunto novo (o 17, Ilusionismo, segue com o Ilusionista Nu Mou)
# Opcional: o Erudito ocupa o Ilusionista Nu Mou; com ele, o Ilusionista sai do jogo (as duas vagas viram classes novas).
# O plano aprovado na Fase 1 dizia que o Ilusionista ficaria no Nu Mou, então o padrão é sem o Erudito (make_fase3 --com-erudito).
OPTIONAL = {'eru'}

def active(with_optional=False):
    return [c for c in CLASSES if with_optional or c['key'] not in OPTIONAL]
