# -*- coding: utf-8 -*-
"""Fase 2 do plano de expansão: conteúdo só com dados, sobre a ROM de 32 MB (tradução + v1 + v2 + Fase 0).
Fonte única: o gerador (tools/fase2.py) lê este arquivo; o simulador lê sim_mods()/new_skills(); as notas do patch também.

Módulos (cada um pode ser desligado no gerador com --sem NOME):
  afinidades    D1: cada classe teme um elemento (x1,5) e resiste a outro (x0,5)
  requisitos    D4: Paladino e Defensor chegam mais cedo (tabela de requisitos movida para a área de 32 MB)
  habilidades   habilidades novas com ID próprio (nome e descrição novos) + mudanças em habilidades existentes
  classes       movimento e crescimento
  itens         itens refeitos: contra-jogo (D3), bastões (D2), armas vampíricas, cajado de cura, mantos de afinidade, mobilidade

Valores de afinidade (testados no mGBA escrevendo os 8 bytes de afinidade da unidade na RAM e lançando Gelo, alvo com 12 de dano):
  0 fraco (x1,5: 13 -> 19)  1 normal  2 nulo (0)  3 absorve (cura)  4 metade (x0,5: 6)  5-7 agem como normal.
  O jogo copia a afinidade da classe para a unidade no início da batalha (nenhuma leitura da tabela de classes durante o golpe)."""

ELEMS = ['Fogo', 'Vento', 'Terra', 'Água', 'Gelo', 'Raio', 'Sagrado', 'Trevas']     # ordem dos campos de 3 bits (bit 3 + 3k)
WEAK, NORMAL, NULL, ABSORB, HALF = 0, 1, 2, 3, 4

# ---------------------------------------------------------------- D1: afinidades (ID da classe: (teme, resiste))
# Os 5 slots que viram classes novas na Fase 3 (8, 22, 30, 32, 42) ficam de fora.
# Regra (2ª rodada do simulador): classes abaixo da média temem um elemento raro nos kits (Vento, Água: 4 habilidades cada) e resistem
# a um comum (Fogo 16, Sagrado 22, Gelo 9, Raio 8); classes do topo temem um elemento comum. Na 1ª rodada, temas sem essa regra
# derrubaram Soldado, Esgrimista, Atiradora e Metamorfo e deixaram os curandeiros intocados.
AFFINITY = {
    # Humano
    1: ('Água', 'Raio'),       # Soldado
    2: ('Trevas', 'Sagrado'),  # Paladino
    3: ('Gelo', 'Fogo'),       # Lutador
    4: ('Vento', 'Gelo'),      # Ladrão
    5: ('Raio', 'Água'),       # Ninja
    6: ('Trevas', 'Sagrado'),  # Mago Branco (temer Fogo derrubava a classe no nível 10 sem mexer no 45)
    7: ('Sagrado', 'Trevas'),  # Mago Negro
    9: ('Gelo', 'Água'),       # Mago Azul
    10: ('Fogo', 'Vento'),     # Arqueiro
    11: ('Gelo', 'Terra'),     # Caçador
    # Bangaa (sangue frio: o gelo pesa)
    12: ('Gelo', 'Fogo'),      # Guerreiro
    13: ('Raio', 'Fogo'),      # Dragoon
    14: ('Vento', 'Terra'),     # Defensor
    15: ('Água', 'Fogo'),      # Gladiador
    16: ('Raio', 'Terra'),      # Monge Branco
    17: ('Trevas', 'Sagrado'), # Bispo
    18: ('Gelo', 'Raio'),       # Templário
    # Nu Mou
    19: ('Trevas', 'Sagrado'), # Mago Branco
    20: ('Sagrado', 'Trevas'), # Mago Negro
    21: ('Raio', 'Gelo'),      # Mago Temporal
    23: ('Fogo', 'Água'),      # Alquimista
    24: ('Vento', 'Terra'),     # Domador
    25: ('Vento', 'Trevas'),    # Metamorfo
    26: ('Vento', 'Raio'),     # Sábio
    # Viera
    27: ('Vento', 'Fogo'),      # Esgrimista
    28: ('Raio', 'Terra'),      # Elementalista
    29: ('Gelo', 'Fogo'),      # Maga Vermelha
    31: ('Raio', 'Sagrado'),    # Invocadora
    33: ('Sagrado', 'Trevas'), # Assassina
    34: ('Água', 'Fogo'),       # Atiradora
    # Moogle
    35: ('Água', 'Terra'),      # Animista
    36: ('Raio', 'Gelo'),      # Cavaleiro Mog
    37: ('Água', 'Fogo'),      # Artilheiro
    38: ('Vento', 'Gelo'),      # Ladrão
    39: ('Vento', 'Terra'),    # Malabarista
    40: ('Água', 'Raio'),      # Engenhoqueiro
    41: ('Sagrado', 'Trevas'), # Mago Negro
}

def affinity_word(weak, resist):
    w = 0
    for k, e in enumerate(ELEMS):
        v = WEAK if e == weak else HALF if e == resist else NORMAL
        w |= v << (3 + 3 * k)
    return w

# ---------------------------------------------------------------- D4: requisitos (ID da classe -> [(ID da classe exigida, nº de habilidades)])
REQUIREMENTS = {
    2: [(1, 1)],     # Paladino: Soldado x2 -> x1
    14: [(12, 1)],   # Defensor: Guerreiro x2 -> x1 (Dragoon e Gladiador seguem com x2)
}

# ---------------------------------------------------------------- habilidades
# efeitos (ID na ROM, texto no formato do simulador)
FX = {
    'DMG': (63, 'AType, Default, 100% Damage'),
    'HALF': (198, 'AType, Default, 50% Damage'),
    'DISPEL': (106, '100%H, Default, Dispel'),
    'BLIND_D': (85, 'SType, Default, Eff1Dep: Inflict Blind'),
    'SLOW_D': (103, 'SType, Default, Eff1Dep: Inflict Slow'),
    'DELAY_D': (27, '100%H, Default, Eff1Dep: Delay Unit'),
    'BOOST': (131, '100%H, Default, Inflict Boost'),
    'BERSERK': (77, 'SType, Default, Inflict Berserk'),
}
# Habilidades novas: ID próprio a partir de 347 (área de 32 MB), nome e descrição novos. Cada uma ocupa, nas listas de raça,
# a posição de uma habilidade fraca da classe (old): o item que ensinava a antiga passa a ensinar a nova e o custo de AP é mantido.
# A habilidade antiga continua existindo (as outras classes que a usam não mudam).
#   t: registro copiado (alvo, flags, IA); msg: mensagem curta de batalha copiada de uma habilidade com o mesmo efeito
NEW_SKILLS = [
    dict(key='quebra', pt='Quebra-Guarda', desc='Golpe com a arma que\ndissipa os bônus do alvo.', old='Powerbreak', cls=[1], t=79,
         eff=['DMG', 'DISPEL'], anim=0x89, msg=184, rom={}, sim=dict(basis='W', power=None, rng='As Weapon', area='One Unit', mp=0)),
    dict(key='grito', pt='Grito de Guerra', desc='Reforça o próximo\nataque dos aliados.', old='Mindbreak', cls=[1], t=233,
         eff=['BOOST'], anim=0x76, msg=172, rom=dict(power=0, mp=12), sim=dict(rng='Self', area='r1/v2', mp=12)),
    dict(key='sujo', pt='Golpe Sujo', desc='Golpe leve que deixa\no alvo cego.', old='Steal: EXP', cls=[4, 38], t=79,
         eff=['HALF', 'BLIND_D'], anim=0x89, msg=240, rom={}, sim=dict(basis='W', power=None, rng='As Weapon', area='One Unit', mp=0)),
    dict(key='desafio', pt='Desafio', desc='Enfurece as unidades\nao redor (Fúria).', old='Meltdown', cls=[14], t=101,
         eff=['BERSERK'], anim=0x50, msg=82, rom=dict(power=0, mp=8), sim=dict(rng='Self', area='r1/v2 (Not Self)', mp=8)),
    dict(key='flecha', pt='Flecha Lenta', desc='Flecha que fere e\ndeixa o alvo lento.', old='Aim: Legs', cls=[10], t=178,
         eff=['DMG', 'SLOW_D'], anim=0xd7, msg=80, rom={}, sim=dict(basis='W', power=None, rng='As Weapon', area='One Unit', mp=0)),
]
# Mudanças em habilidades existentes (mesmo ID; todas as classes que as usam mudam juntas: aqui cada uma é de uma classe só)
EDIT_SKILLS = [
    dict(name='Blindshot', cls='Artilheiro', what='área raio 1 (como Proteção)', rom=dict(area=5, varea=2), sim=dict(area='r1/v2')),
    dict(name='Ice Sword', cls='Gladiador', what='+ Lento (como o Gelo do Mago Negro)', eff=['DMG', 'SLOW_D'], anim=0x39,
         sim=dict(eff_add=['SLOW_D'])),
    dict(name='Bolt Sword', cls='Gladiador', what='+ atraso de turno (como o Trovão)', eff=['DMG', 'DELAY_D'], anim=0x36,
         sim=dict(eff_add=['DELAY_D'])),
    dict(name='Fire Sword', cls='Gladiador', what='poder x1,10 (como o Fogo)', power_mult=1.10, sim=dict(power_mult=1.10)),
]

# ---------------------------------------------------------------- classes (ID: campo -> valor)
CLASS_EDITS = {
    4: dict(mov=5),            # Ladrão Humano: 4 -> 5
    38: dict(mov=5),           # Ladrão Moogle: 4 -> 5
    17: dict(mov=4),           # Bispo: 3 -> 4
    2: dict(g_atk=+0.4, g_def=+0.4),   # Paladino: crescimento de ATK e DEF +0,4 por nível (~+5% no nível 25)
}

# ---------------------------------------------------------------- itens refeitos (índice: alterações)
# mask: estágios da loja (0x10 = 1, 0x20 = 2, 0x40 = 3) + nibble da categoria igual ao dos itens vendidos do mesmo tipo
# fx: os 3 espaços de efeito; preço: compra (venda = metade)
ITEM_EDITS = {
    # D3 contra-jogo à venda antes da metade do jogo (estágio 2)
    360: dict(family='contra-jogo', mask=0x60, price=6000, pow=3, spd=0, note='Nulo Pare e Lento; atributos reduzidos'),  # Star Armlet
    278: dict(family='contra-jogo', mask=0x68, fx=[0x34, 0, 0], note='Nulo Petrificar'),                                # Circlet
    355: dict(family='contra-jogo', mask=0x60, price=6000, note='Nulo Sono e Destino, mais cedo e mais barato'),         # Fortune Ring
    282: dict(family='contra-jogo', mask=0x68, price=4000, note='Nulo Silêncio'),                                        # Gold Hairpin
    # D2 bastões que realçam um elemento (já existiam, nunca vendidos)
    141: dict(family='bastão elemental', mask=0x4b, price=6000, note='Realça Fogo'),       # Flame Rod
    142: dict(family='bastão elemental', mask=0x4b, price=6000, note='Realça Raio'),       # Thor Rod
    143: dict(family='bastão elemental', mask=0x4b, price=6000, note='Realça Gelo'),       # Chill Rod
    # armas vampíricas (efeito 0x3D: absorve HP ao acertar)
    6: dict(family='vampírica', mask=0x4b, price=4000, note='Absorve HP (já tinha), agora à venda'),   # Blood Sword
    93: dict(family='vampírica', mask=0x4b, price=6000, fx=[0x3D, 0, 0], note='Absorve HP'),          # Silver Rapier
    69: dict(family='vampírica', fx=[0x3D, 0, 0], note='Absorve HP (só em missão/saque)'),             # Tabarise
    # cajado de cura (0x3F: o golpe cura o alvo)
    126: dict(family='cajado de cura', fx=[0x3F, 0, 0], note='O golpe cura o alvo'),                    # Bless Staff
    # mantos de afinidade: absorve um elemento e teme o oposto
    327: dict(family='afinidade', mask=0x48, price=5000, fx=[0x01, 0x18, 0], note='Absorve Fogo, fraco a Gelo'),   # Blaze Robe
    329: dict(family='afinidade', mask=0x48, price=5000, fx=[0x15, 0x04, 0], note='Absorve Gelo, fraco a Fogo'),   # Flurry Robe
    328: dict(family='afinidade', mask=0x48, price=5000, fx=[0x1A, 0x13, 0], note='Absorve Raio, fraco a Água'),   # Thunder Robe
    # mobilidade
    345: dict(family='mobilidade', mask=0x48, price=8000, note='Velocidade +2, agora à venda'),   # Galmia Shoes
    344: dict(family='mobilidade', mask=0x48, price=5000, note='Salto +2, agora à venda'),        # Germinas
}


def sim_mods(abil_by_name):
    """Mods do simulador para as habilidades existentes alteradas (nome -> dict no formato do exp3.apply_ctx)."""
    out = {}
    for e in EDIT_SKILLS:
        a = abil_by_name.get(e['name'])
        if a is None: continue
        m = {}
        s = e['sim']
        if 'area' in s: m['area'] = s['area']
        if 'eff_add' in s:
            m['eff'] = [FX['DMG'][1]] + [FX[k][1] for k in s['eff_add']]
        if 'power_mult' in s and a.power: m['power'] = round(a.power * s['power_mult'])
        out[e['name']] = m
    return out
