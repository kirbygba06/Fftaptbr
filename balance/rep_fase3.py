# -*- coding: utf-8 -*-
"""Relatório da Fase 3 (gerado a partir do da Fase 2) no simulador: efeito de cada classe na vitória do time (pp) na base (v2) e com a Fase 2, nos níveis 10/25/45,
e uso das habilidades novas/alteradas. Uso: python3 rep_fase2.py exp3_team_f2_base.json exp3_team_f2_f2.json [saida.md]"""
import json, sys, statistics as S, sim
import fase2_design as D
import fase3_design as D3
NEWN = {c['slot']: c['pt'] for c in D3.active(False)}
ENN = {'cng': 'Dark Knight', 'eru': 'Scholar', 'sac': 'Mog Priest', 'vrd': 'Green Mage', 'lar': 'Arcane Blade'}
J = {str(j['id']): j for j in sim.load()['jobs'] if j['id'] <= 42}
RACE = {1: 'Humano', 2: 'Bangaa', 3: 'Nu Mou', 4: 'Viera', 5: 'Moogle'}
B, F = (json.load(open(p)) for p in sys.argv[1:3])
LV = ('10', '25', '45')
e = lambda d, lv, k: 25 * d[lv]['coef'][k] if k in d[lv]['avail'] and k in d[lv]['coef'] else None
out = []
P = out.append
P('| Classe | 10 base | 10 F3 | 25 base | 25 F3 | 45 base | 45 F3 | Δ média |')
P('|---|---|---|---|---|---|---|---|')
ok_b = ok_f = n = 0; rows = []
for k, j in J.items():
    vb = [e(B, lv, k) for lv in LV]; vf = [e(F, lv, k) for lv in LV]
    if all(v is None for v in vb): continue
    n += 1
    ok_b += sum(1 for v in vb if v is not None and abs(v) <= 5) >= 2
    ok_f += sum(1 for v in vf if v is not None and abs(v) <= 5) >= 2
    ds = [f - b for b, f in zip(vb, vf) if b is not None and f is not None]
    rows.append((S.mean(ds) if ds else 0, '| %s%s %s | %s | %.1f |' % (('**%s** (era %s)' % (NEWN[j['id']], j['name'])) if j['id'] in NEWN else j['name'], '', RACE[j['race']], ' | '.join(
        '%s | %s' % ('—' if b is None else '%+.1f' % b, '—' if f is None else '%+.1f' % f) for b, f in zip(vb, vf)), S.mean(ds) if ds else 0)))
for _, r in sorted(rows, key=lambda x: x[0]): P(r)
sd = lambda d, lv: S.pstdev([v for v in (e(d, lv, k) for k in J) if v is not None])
P('')
P('Dentro de ±5 pp em 2 de 3 níveis: base %d de %d, Fase 3 %d de %d.' % (ok_b, n, ok_f, n))
P('Desvio entre classes (pp), 10/25/45: base %s; Fase 3 %s.' % ('/'.join('%.1f' % sd(B, lv) for lv in LV), '/'.join('%.1f' % sd(F, lv) for lv in LV)))
P('')
P('Uso das habilidades das classes novas (% das vezes em que estava disponível e foi a escolhida):')
P('')
P('| Habilidade | Classe | 10 | 25 | 45 |')
P('|---|---|---|---|---|')
names = [(s['pt'], ENN[c['key']]) for c in D3.active(False) for s in c['kit']]
for ab, c in names:
    cells = []
    for lv in LV:
        key = '%s|%s' % (c, ab); m = F[lv]['evalln'].get(key, 0)
        cells.append('%.1f%%' % (100 * F[lv]['best'].get(key, 0) / m) if m > 100 else '—')
    P('| %s | %s | %s |' % (ab, c, ' | '.join(cells)))
txt = '\n'.join(out); print(txt)
if len(sys.argv) > 3: open(sys.argv[3], 'w').write(txt + '\n')
