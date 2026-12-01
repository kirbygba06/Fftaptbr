# -*- coding: utf-8 -*-
"""Notas da Fase 4 (classes novas com ID próprio), geradas da ROM v5 e de balance/fase4_design.py.
Uso: python3 tools/fase4_notes.py ROM_V5_32MB.gba > expansao/fase4/NOTAS_FASE4.md"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'balance'))
import fase2 as F2, fase4_design as D, asm_hooks as H, motor as M
import build_patch as B
import romdata
EN_ITEM = {it['idx']: it['name'] for it in romdata.items()}

r = open(sys.argv[1], 'rb').read()
u16 = lambda a: struct.unpack_from('<H', r, a)[0]
NAMES = {**B.CLASSES, **B.MONSTERS, **B.WEAPONS}
RACE = {1: 'Humano', 2: 'Bangaa', 3: 'Nu Mou', 4: 'Viera', 5: 'Moogle'}
BASE = {2: 'Paladino', 26: 'Sábio', 35: 'Animista', 30: 'Maga Branca Viera', 27: 'Esgrimista', 12: 'Guerreiro'}
PT = {1: 'Soldado', 7: 'Mago Negro', 19: 'Mago Branco', 20: 'Mago Negro', 35: 'Animista', 27: 'Esgrimista', 12: 'Guerreiro'}
JI = lambda i: F2.JOB + 0x34 * i


def teachers(ci, p):
    out = []
    for i in range(1, 376):
        e = r[F2.ITEM + 0x20 * i + 0x1D]
        if not e: continue
        a = F2.TEACH + 20 * e
        if any(r[a + 2 + 2 * k] == ci and r[a + 3 + 2 * k] == p for k in range(min(r[a], 9))):
            out.append(NAMES.get(u16(F2.ITEM + 0x20 * i)) or EN_ITEM.get(i, 'item %d' % i))
    return out


P = print
P('# Notas da Fase 4 (v5): classes novas sem tirar nenhuma\n')
P('A v5 corrige a Fase 3: nenhuma classe sai do jogo. O Ilusionista (Humano e Nu Mou), a Maga Branca e a Arqueira da Viera e o')
P('Mago Temporal do Moogle voltam a ser como no original, e a Atiradora volta a exigir habilidades de Arqueira. As classes novas')
P('ganham IDs próprios, com ganchos em código (ASM). O Bangaa também ganha a sua classe, o Trapaceiro.')
P('Gerado por `tools/fase4_notes.py` a partir da ROM e de `balance/fase4_design.py`.\n')
P('| Classe | Raça | Papel | Requisito | Visual |\n|---|---|---|---|---|')
for c in D.CLASSES:
    req = ' + '.join('%s x%d' % (PT[k], n) for k, n in c['req']) or 'nenhum (classe inicial)'
    P('| **%s** | %s | %s | %s | sprite de %s |' % (c['pt'], RACE[c['race']], c['role'], req, BASE[c['base']]))
P('')
for c in D.CLASSES:
    j = JI(c['index']); L = F2.race_list(r, r[j + 4])
    P('## %s (%s)\n' % (c['pt'], RACE[c['race']]))
    P('%s Comando: **%s**. Teme %s (x1,5) e resiste a %s (x0,5).\n' % (c['desc'].replace('\n', ' '), c['set_name'], *c['affinity']))
    P('| Habilidade | O que faz | MP | AP | Item que ensina |\n|---|---|---|---|---|')
    for p, s in zip(range(r[j + 0x2E], r[j + 0x2F] + 1), c['kit']):
        a = F2.abil(u16(L + 8 * p + 4))
        P('| %s | %s | %d | %d | %s |' % (s['pt'], s['desc'].replace('\n', ' '), r[a + 4], r[L + 8 * p + 7] * 10, ', '.join(teachers(c['index'], p)) or '-'))
    p0 = r[j + 0x2E] + len(c['kit'])
    for p, rs in zip(range(p0, r[j + 0x2F] + 1), D.CLASS_RS[c['key']]):
        P('| %s | %s | - | %d | %s |' % (rs, 'reação' if r[L + 8 * p + 6] == 2 else 'suporte', r[L + 8 * p + 7] * 10, ', '.join(teachers(c['index'], p)) or '-'))
    P('')
P('## Mudanças de motor\n')
P('- **Encanto dura 2 turnos** (antes 3).')
P('- **Dragonheart (Coração de Dragão) vale uma vez por batalha.** Depois de dar Auto-Vida uma vez, não dispara de novo até a próxima batalha (ao retomar uma batalha suspensa, volta a valer).')
P('- **Combo:** o multiplicador do golpe final passa de (10 + 4×JP)/10 para (10 + 2×JP)/10. Com 10 de JP, cai de 5× para 3×.')
P('')
P('## O que você precisa saber\n')
P('- Requisitos: a classe aparece no Mudar Classe quando a unidade da raça certa tem as habilidades de ação exigidas.')
P('- Cada classe nova, menos o Cavaleiro Negro, ensina uma reação e um suporte que já existem em outra raça, mas não na dela.')
P('- O Cavaleiro Negro tem 6 habilidades (Terror e Golpe Brutal ficaram de fora). O save guarda o AP de no máximo 144 posições por')
P('  unidade, e o Humano já usava 142. As habilidades 3 a 6 do Cavaleiro Negro guardam o AP em posições que nenhuma classe de clã usa.')
P('- Saves antigos funcionam. Na Fase 3, quem estava numa classe trocada volta à classe original (Ilusionista, Arqueira etc.).')
P('- A etiqueta de classe ao lado das habilidades novas (no Info da loja) mostra "EXPERT": é um gráfico e fica para depois.')
