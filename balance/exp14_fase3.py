# -*- coding: utf-8 -*-
"""Fase 3 no simulador: base = v3 (v2 + Fase 2 completa) contra v3 + as 5 classes novas.
As classes novas ocupam os slots 8, 22, 30, 32, 42 (mesmos IDs), com nome, atributos, perfil, kit, requisito e afinidade novos.
Uso: python3 exp14_fase3.py base|f3 [seed]   (F3_ERUDITO=1 inclui o Erudito opcional)"""
import os, sys, copy, json, re
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'base'
_argv = sys.argv; sys.argv = ['exp13_fase2.py', 'f2']          # aplica a Fase 2 inteira (mesmo código do exp13)
import exp13_fase2 as E13
sys.argv = _argv
import sim, sim2, progression, exp3, fase3_design as D
from romdata import abilities

EN = {'cng': 'Dark Knight', 'eru': 'Scholar', 'sac': 'Mog Priest', 'vrd': 'Green Mage', 'lar': 'Arcane Blade'}
OLD = {8: 'Illusionist', 22: 'Illusionist', 30: 'White Mage', 32: 'Archer', 42: 'Time Mage'}
PROF = {'cng': sim.PHYS, 'eru': sim.MAGE, 'sac': sim.HEAL, 'vrd': sim.HEAL, 'lar': sim.PHYS}
ABN = {a['idx']: a['name'] for a in abilities()}
WEAPON_T = {D.GOLPE, 322}


def new_ab(s):
    a = sim2.Ab(); a.name = s['pt']; a.elem = s['elem'] if s['elem'] not in (None, '-') else None
    tmpl = sim2.CAT.get(sim2.norm(ABN.get(s['t'], '')))
    if s['t'] in WEAPON_T:
        a.basis, a.power, a.rng, a.area, a.mp = 'W', None, 'As Weapon', 'One Unit', 0
    elif tmpl is not None:
        a.basis, a.power, a.rng, a.area, a.mp = tmpl.basis, tmpl.power, tmpl.rng, tmpl.area, tmpl.mp
        if a.elem is None: a.elem = getattr(tmpl, 'elem', None)
    else:                                                     # templates fora do guia (Ether, Dragon Force, Circle, 100 Wool)
        a.basis, a.power, a.rng, a.area, a.mp = None, None, '4', 'One Unit', 0
        if s['t'] == 228: a.rng = a.area = 'Self'
    if s['eff'] is not None: a.eff = [x for x in (sim2.parse_effect(D.FX[k][1]) for k in s['eff']) if x]
    elif tmpl is not None: a.eff = list(tmpl.eff)
    else:
        fx = {276: ['ALLUP'], 303: ['MPOWDOWN_D'], 228: ['PROTECT', 'SHELL'], 254: ['MP80']}.get(s['t'], [])
        if s['t'] == 303: a.eff = [sim2.parse_effect('SType, Default, Inflict WAtk DOWN'), sim2.parse_effect(D.FX['MPOWDOWN_D'][1])]
        else: a.eff = [sim2.parse_effect(D.FX[k][1]) for k in fx]
    r = s['rom']
    if 'mp' in r: a.mp = r['mp']
    if 'power' in r: a.power = r['power']; a.basis = a.basis or 'M'
    return a


CL = D.active(bool(os.environ.get('F3_ERUDITO')))
if LABEL == 'f3':
    for c in CL:
        n = EN[c['key']]; sim.PROFILE[n] = PROF[c['key']]
        old = [k for k in progression.KIT if k['cls'] == OLD[c['slot']] and k['type'] == 'A'][:len(c['kit'])]
        for s, o in zip(c['kit'], old):
            sim2.CAT[sim2.norm(s['pt'])] = new_ab(s)
            for K in (sim2.KIT, progression.KIT):
                K.append(dict(cls=n, name=s['pt'], item=o['item'], ap=o['ap'], type='A', desc=s['desc']))
        for K in (sim2.KIT, progression.KIT):                 # suportes da classe antiga (reação/suporte ficam no slot)
            for k in [k for k in K if k['cls'] == OLD[c['slot']] and k['type'] == 'S']:
                K.append(dict(k, cls=n))
        en = {1: 'Soldier', 7: 'Black Mage', 19: 'White Mage', 20: 'Black Mage', 35: 'Animist', 27: 'Fencer'}
        progression.PREREQ.setdefault(c['race'], {})[n] = [(en[k], v) for k, v in c['req']]
        sim2.AFF[c['slot']] = {c['affinity'][0]: 1.5, c['affinity'][1]: 0.5}
    progression.PREREQ[1].pop('Illusionist', None)
    if any(c['key'] == 'eru' for c in CL): progression.PREREQ[3].pop('Illusionist', None)
    progression.PREREQ[4]['Sniper'] = [('Fencer', 2)]
    progression.INIT[4] = ['Fencer', 'Green Mage']
    _orig = exp3.spec_build

    def spec_build(spec):
        s = _orig(spec)
        J = {j['id']: j for j in s['jobs']}
        for c in CL:
            j = J[c['slot']]
            if c['stats_from']:
                b = J[c['stats_from']]
                for k in ('hp', 'mp', 'spd', 'atk', 'dfn', 'pow', 'res', 'g_hp', 'g_mp', 'g_spd', 'g_atk', 'g_def', 'g_pow', 'g_res', 'mov', 'jmp', 'eva', 'sres'):
                    j[k] = b[k]
            for k, v in c['stat_mods'].items(): j[k] = v if k == 'mov' else j[k] + v
            j['name'] = EN[c['key']]
        return s
    exp3.spec_build = spec_build

if __name__ == '__main__':
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 101
    E13.R.run_team_n('f3_' + LABEL, E13.spec(), {'25': 12000, '10': 4000, '45': 6000}, seed=seed)
