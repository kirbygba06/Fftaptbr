# -*- coding: utf-8 -*-
"""Fase 2 no simulador: base = v2 (o que está no BPS da Fase 0) contra v2 + Fase 2.
Mesmo simulador para os dois lados; a Fase 2 liga, conforme o rótulo:
  aff   afinidades elementais por classe (D1; fraco x1,5 e metade x0,5, medidos no mGBA)
  hab   habilidades novas (ID próprio, só na classe indicada) e habilidades existentes editadas
  cls   movimento/crescimento e requisitos (Paladino e Defensor mais cedo)
Uso: python3 exp13_fase2.py base|f2|f2_semaff|f2_soaff [seed]
Tudo é aplicado no nível do módulo, antes do Pool (os processos filhos herdam por fork)."""
import os, sys, copy
os.environ.setdefault('PROG', '2'); os.environ.setdefault('APB', '40'); os.environ.setdefault('SEC', '1')
import exp8_round as R, exp9_area as A, final1 as F, v2_design as V, fase2_design as D
import sim2, progression

LABEL = sys.argv[1] if len(sys.argv) > 1 else 'base'
PARTS = {'base': (), 'f2': ('aff', 'hab', 'cls'), 'f2_semaff': ('hab', 'cls'), 'f2_soaff': ('aff',)}[LABEL]

CLS_EN = {1: 'Soldier', 4: 'Thief', 38: 'Thief', 14: 'Defender', 10: 'Archer'}


def new_ab(s):
    """Ab do simulador para uma habilidade nova (modelo = template do simulador mais próximo)."""
    a = sim2.Ab(); a.name = s['pt']; a.elem = None; m = s['sim']
    a.basis = m.get('basis'); a.power = m.get('power'); a.mp = m.get('mp', 0); a.rng = m['rng']; a.area = m['area']
    a.eff = [x for x in (sim2.parse_effect(D.FX[k][1]) for k in s['eff']) if x]
    return a


if 'aff' in PARTS:
    for cid, (w, r) in D.AFFINITY.items(): sim2.AFF[cid] = {w: 1.5, r: 0.5}
if 'hab' in PARTS:
    for s in D.NEW_SKILLS:
        sim2.CAT[sim2.norm(s['pt'])] = new_ab(s)
        classes = {CLS_EN[c] for c in s['cls']}
        for K in (sim2.KIT, progression.KIT):
            for k in K:
                if k['cls'] in classes and sim2.norm(k['name']) == sim2.norm(s['old']): k['name'] = s['pt']
if 'cls' in PARTS:
    progression.PREREQ[1]['Paladin'] = [('Soldier', 1)]
    progression.PREREQ[2]['Defender'] = [('Warrior', 1)]


def spec():
    sp = F.build3()
    sp['mods'] = A.merge(sp['mods'], V.sim_mods())          # v2 (habilidades em slots reaproveitados + Véus)
    if 'hab' in PARTS:
        by = {a.name: a for a in sim2.CAT.values()}
        sp['mods'] = A.merge(sp['mods'], D.sim_mods(by))
    if 'cls' in PARTS:
        jm = {}
        for cid, ed in D.CLASS_EDITS.items():
            ch = {}
            for k, v in ed.items():
                if k == 'mov': ch['mov'] = v
                else: ch[k] = ('+', v)
            jm[cid] = ch
        sp['jobmods'] = jm
    return sp


if __name__ == '__main__':
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 101
    R.run_team_n('f2_' + LABEL + ('' if seed == 101 else '_s%d' % seed), spec(), {'25': 12000, '10': 4000, '45': 6000}, seed=seed)
