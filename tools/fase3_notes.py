# -*- coding: utf-8 -*-
"""Notas da Fase 3 (classes novas), geradas da ROM v4 e de balance/fase3_design.py.
Uso: python3 tools/fase3_notes.py ROM_V4_32MB.gba [--com-erudito] > expansao/fase3/NOTAS_FASE3.md"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'balance'))
import fase2 as F2, fase3_design as D

r = open(sys.argv[1], 'rb').read()
OPT = '--com-erudito' in sys.argv
CL = D.active(OPT)
u16 = lambda a: struct.unpack_from('<H', r, a)[0]
RACE = {1: 'Humano', 2: 'Bangaa', 3: 'Nu Mou', 4: 'Viera', 5: 'Moogle'}
OLD = {8: 'Ilusionista Humano', 22: 'Ilusionista Nu Mou', 30: 'Maga Branca Viera', 32: 'Arqueira Viera', 42: 'Mago Temporal Moogle'}
BASE = {2: 'Paladino', 26: 'Sábio', 35: 'Animista', 30: 'Maga Branca Viera', 27: 'Esgrimista'}
PT = {1: 'Soldado', 7: 'Mago Negro', 19: 'Mago Branco', 20: 'Mago Negro', 35: 'Animista', 27: 'Esgrimista'}
P = print
P('# Notas da Fase 3 (v4): classes novas\n')
P('%s classes novas (o Bangaa ganha a sua, o Trapaceiro, na Fase 4). Cada uma ocupa o lugar de uma classe que se repetia entre raças:' % ('Cinco' if OPT else 'Quatro'))
P('quem era dessa classe passa a ser da nova, e as armas que ensinavam as habilidades antigas passam a ensinar as novas.')
P('Gerado por `tools/fase3_notes.py` a partir da ROM e de `balance/fase3_design.py`.\n')
P('| Classe | Raça | No lugar de | Papel | Requisito | Visual |\n|---|---|---|---|---|---|')
for c in CL:
    req = ' + '.join('%s x%d' % (PT[k], n) for k, n in c['req']) or 'nenhum (classe inicial)'
    P('| **%s** | %s | %s | %s | %s | sprite de %s |' % (c['pt'], RACE[c['race']], OLD[c['slot']], c['role'], req, BASE[c['base']]))
P('\nA Atiradora (Viera) passa a exigir 2 habilidades de Esgrimista (antes: Arqueira).\n')
for c in CL:
    j = F2.job(c['slot']); L = F2.race_list(r, r[j + 4])
    P('## %s (%s)\n' % (c['pt'], RACE[c['race']]))
    P('%s Comando: **%s**. Teme %s (x1,5) e resiste a %s (x0,5).\n' % (c['desc'].replace('\n', ' '), c['set_name'], *c['affinity']))
    P('| Habilidade | O que faz | MP | AP |\n|---|---|---|---|')
    pos = [p for p in range(r[j + 0x2E], r[j + 0x2F] + 1) if r[L + 8 * p + 6] == 1]
    for p, s in zip(pos, c['kit']):
        aid = u16(L + 8 * p + 4); a = F2.abil(aid)
        P('| %s | %s | %d | %d |' % (s['pt'], s['desc'].replace('\n', ' '), r[a + 4], r[L + 8 * p + 7] * 10))
    P('')
P('## O que você precisa saber\n')
P('- Personagens do save que estavam numa dessas classes viram a classe nova. O comando e a afinidade da classe nova entram quando o personagem muda de classe (troque para outra e volte).')
P('- Equipamento que a classe nova não usa sai na troca (ex.: a Arqueira que vira Lâmina Arcana perde o arco).')
P('- Classes que saem de uma raça: o Humano perde o Ilusionista%s; o Moogle perde o Mago Temporal (segue no Nu Mou); a Viera perde a Maga Branca e a Arqueira (seguem no Humano e no Nu Mou).' % (' e o Nu Mou também (com o Erudito, o Ilusionista sai do jogo)' if OPT else ' (segue no Nu Mou)'))
if not OPT: P('- O Erudito (Nu Mou) está pronto mas é opcional: ocupa a vaga do Ilusionista Nu Mou e tiraria o Ilusionista do jogo. Ele vem no `FFTA_ptBR_v4_32MB_com_erudito.bps`.')
P('- A etiqueta de classe ao lado das habilidades (ex.: "ILU") é um gráfico ligado à vaga e ainda mostra a classe antiga.')
