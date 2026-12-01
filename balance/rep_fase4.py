# -*- coding: utf-8 -*-
"""Relatório da Fase 4 no simulador: efeito de cada classe na vitória do time (pp) na base (v3) e com as classes novas da Fase 4
(adicionadas, sem tirar nenhuma), nos níveis 10/25/45, e uso das habilidades novas.
Uso: python3 rep_fase4.py exp3_team_f4_base.json exp3_team_f4_f4.json [saida.md]"""
import json, sys, statistics as S, sim
import fase4_design as D
EN = {'cng': 'Dark Knight', 'eru': 'Scholar', 'sac': 'Mog Priest', 'vrd': 'Green Mage', 'lar': 'Arcane Blade', 'trp': 'Trickster'}
J = {str(j['id']): (j['name'], j['race']) for j in sim.load()['jobs'] if j['id'] <= 42}
NEW = {str(c['index'] - 1): c for c in D.CLASSES}
J.update({k: ('**%s** (nova)' % c['pt'], c['race']) for k, c in NEW.items()})
RACE = {1: 'Humano', 2: 'Bangaa', 3: 'Nu Mou', 4: 'Viera', 5: 'Moogle'}
B, F = (json.load(open(p)) for p in sys.argv[1:3])
LV = ('10', '25', '45')
e = lambda d, lv, k: 25 * d[lv]['coef'][k] if k in d[lv]['avail'] and k in d[lv]['coef'] else None
out = []
P = out.append
P('| Classe | Raça | 10 base | 10 F4 | 25 base | 25 F4 | 45 base | 45 F4 |')
P('|---|---|---|---|---|---|---|---|')
okb = okf = nb = nf = 0; rows = []
fmt = lambda v: '—' if v is None else '%+.1f' % v
for k, (name, race) in J.items():
    vb = [e(B, lv, k) for lv in LV]; vf = [e(F, lv, k) for lv in LV]
    if all(v is None for v in vb + vf): continue
    if any(v is not None for v in vb): nb += 1; okb += sum(1 for v in vb if v is not None and abs(v) <= 5) >= 2
    if any(v is not None for v in vf): nf += 1; okf += sum(1 for v in vf if v is not None and abs(v) <= 5) >= 2
    key = next((v for v in vf[::-1] if v is not None), 0)
    rows.append((key, '| %s | %s | %s |' % (name, RACE[race], ' | '.join('%s | %s' % (fmt(b), fmt(f)) for b, f in zip(vb, vf)))))
for _, r in sorted(rows, key=lambda x: x[0]): P(r)
sd = lambda d, lv: S.pstdev([v for v in (e(d, lv, k) for k in J) if v is not None])
P('')
P('Dentro de ±5 pp em 2 de 3 níveis: base %d de %d classes; Fase 4 %d de %d.' % (okb, nb, okf, nf))
P('Desvio entre classes (pp), 10/25/45: base %s; Fase 4 %s.' % ('/'.join('%.1f' % sd(B, lv) for lv in LV), '/'.join('%.1f' % sd(F, lv) for lv in LV)))
P('')
P('Uso das habilidades das classes novas (% das vezes em que estava disponível e foi a escolhida):')
P('')
P('| Habilidade | Classe | 10 | 25 | 45 |')
P('|---|---|---|---|---|')
for c in D.CLASSES:
    for s in c['kit']:
        cells = []
        for lv in LV:
            key = '%s|%s' % (EN[c['key']], s['pt']); m = F[lv]['evalln'].get(key, 0)
            cells.append('%.1f%%' % (100 * F[lv]['best'].get(key, 0) / m) if m > 100 else '—')
        P('| %s | %s | %s |' % (s['pt'], c['pt'], ' | '.join(cells)))
txt = '\n'.join(out); print(txt)
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(txt + '\n')
