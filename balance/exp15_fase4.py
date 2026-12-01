# -*- coding: utf-8 -*-
"""Fase 4 no simulador: base = v3 (v2 + Fase 2 completa) contra v3 + as 6 classes novas da Fase 4.
Diferente da Fase 3, nenhuma classe sai: as novas entram como jobs extras (IDs 115+), com atributos, equipamento, perfil, kit,
requisito e afinidade próprios, e (Fase 4.1) reação e suporte copiados de outras raças (o Cavaleiro Negro não tem).
Uso: python3 exp15_fase4.py base|f4 [seed]"""
import sys, copy
LABEL = sys.argv[1] if len(sys.argv) > 1 else 'base'
_argv = sys.argv; sys.argv = ['exp14_fase3.py', 'base']        # Fase 2 inteira + new_ab do exp14 (sem aplicar a Fase 3)
import exp14_fase3 as E14
sys.argv = _argv
import sim, sim2, progression, exp3, fase4_design as D

E13 = E14.E13
EN = {'cng': 'Dark Knight', 'eru': 'Scholar', 'sac': 'Mog Priest', 'vrd': 'Green Mage', 'lar': 'Arcane Blade', 'trp': 'Trickster'}
PROF = {'cng': sim.PHYS, 'eru': sim.MAGE, 'sac': sim.HEAL, 'vrd': sim.HEAL, 'lar': sim.PHYS, 'trp': sim.PHYS}
RS_EN = {'Auto-Regen': 'Auto-Regen', 'Concentrar': 'Concentrate', 'Absorver MP': 'Absorb MP', 'Meio MP': 'Half MP',
         'Apressar Final': 'Last Quicken', 'Imunidade': 'Immunity', 'Contra Ataque': 'Counter', 'Mão Dupla': 'Doublehand', 'Pegar': 'Catch'}
REQ_EN = {1: 'Soldier', 7: 'Black Mage', 19: 'White Mage', 20: 'Black Mage', 35: 'Animist', 27: 'Fencer', 12: 'Warrior'}

if LABEL == 'f4':
    _orig = exp3.spec_build
    for c in D.CLASSES:
        n = EN[c['key']]; sim.PROFILE[n] = PROF[c['key']]
        progression.PREREQ.setdefault(c['race'], {})[n] = [(REQ_EN[k], v) for k, v in c['req']]
        sim2.AFF[c['index'] - 1] = {c['affinity'][0]: 1.5, c['affinity'][1]: 0.5}

    def spec_build(spec):
        s = _orig(spec)
        J = {j['id']: j for j in s['jobs']}
        for c in D.CLASSES:
            n = EN[c['key']]; base = J[c['base']]
            j = copy.deepcopy(J[c['stats_from']] if c.get('stats_from') else base)
            j['id'] = c['index'] - 1; j['name'] = n; j['race'] = c['race']
            if c.get('equip_from'): j['equip'] = J[c['equip_from']]['equip']
            for k, v in c['stat_mods'].items(): j[k] = v if k == 'mov' else j[k] + v
            j['elem'] = {e: (1.5 if e == c['affinity'][0] else 0.5 if e == c['affinity'][1] else 1) for e in j['elem']}
            s['jobs'].append(j)
        return s
    exp3.spec_build = spec_build
    # kit: habilidades novas; o item que ensina é aproximado pelos itens do kit da classe base (o simulador só usa o item para
    # saber quando ele aparece na loja)
    E14.D.FX.update(D.FX)                                     # efeitos novos da Fase 4 (BLIND, IMMO_D) para o new_ab
    _jobs0 = _orig(E13.spec())['jobs']
    NAME = {j['id']: j['name'] for j in _jobs0}
    for c in D.CLASSES:
        n = EN[c['key']]
        items = [k['item'] for k in progression.KIT if k['cls'] == NAME[c['base']] and k['type'] == 'A'] or ['Dagger']
        for i, s in enumerate(c['kit']):
            sim2.CAT[sim2.norm(s['pt'])] = E14.new_ab(s)
            for K in (sim2.KIT, progression.KIT):
                K.append(dict(cls=n, name=s['pt'], item=items[i % len(items)], ap=D.AP_TIERS[i] * 10, type='A', desc=s['desc']))
        for rs in D.CLASS_RS[c['key']]:                       # reação e suporte (Fase 4.1), nomes do catálogo do simulador
            for K in (sim2.KIT, progression.KIT):
                K.append(dict(cls=n, name=RS_EN[rs], item=items[-1], ap=300, type='S', desc=''))

if __name__ == '__main__':
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 101
    sp = E13.spec()
    if LABEL == 'f4': sp = dict(sp, dur={**(sp.get('dur') or {}), 'Charm': 3})   # A1: Encanto 3 -> 2 turnos no jogo (4 -> 3 no simulador)
    E13.R.run_team_n('f4_' + LABEL, sp, {'25': 12000, '10': 4000, '45': 6000}, seed=seed)
