# -*- coding: utf-8 -*-
"""Notas da Fase 2 (o que muda do v2 para o v3), geradas da ROM de 32 MB antes (v2) e depois (v3) e de balance/fase2_design.py.
Uso: python3 tools/fase2_notes.py ROM_V2_32MB.gba ROM_V3_32MB.gba > expansao/fase2/NOTAS_FASE2.md"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'balance'))
import build_patch as b, fase2 as F2, fase2_design as D
from textbanks import _glyph_tables

v2 = open(sys.argv[1], 'rb').read(); v3 = open(sys.argv[2], 'rb').read()
enc, dec80 = _glyph_tables(b.code01)
inv01 = {}
for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?:/'()+[]\"-%&*àáâãéêíóôõúçÀÁÂÊÉÍÓÚ":
    try: inv01.setdefault(b.code01(ch), ch)
    except Exception: pass
u16 = lambda r, a: struct.unpack_from('<H', r, a)[0]; u32 = lambda r, a: struct.unpack_from('<I', r, a)[0]


def dec(r, p):
    s = bytearray(); e = p
    while r[e] != 0 and e - p < 200: s.append(r[e]); e += 1
    if not s: return ''
    if s[0] == 1: return ''.join(inv01.get(g, '-' if g == 0xFF else '') for g in s[1:])
    out, i = '', 0
    while i < len(s):
        if s[i] == 0x80 and i + 1 < len(s): out += dec80.get(s[i + 1], '-' if s[i + 1] == 0xFE else ''); i += 2
        elif s[i] == 0x40 and i + 1 < len(s): out += ' ' if s[i + 1] in (0x73, 0x3E) else ''; i += 2
        else: i += 1
    return out.strip()


def tbl(r, base, i):
    p = u32(r, base + 4 * i); return dec(r, p - 0x08000000) if 0x08000000 <= p < 0x0A000000 else ''


menu_base = lambda r: u32(r, F2.MENU_REFS[0]) - 0x08000000
NAME = lambda r, i: tbl(r, b.EN_NAMES, i)
job_pt = lambda jid: NAME(v3, u16(v3, F2.job(jid)))
item_pt = lambda idx: NAME(v3, u16(v3, F2.ITEM + 0x20 * idx))
abil_pt = lambda r, aid: tbl(r, menu_base(r), u16(r, F2.abil(aid)))
RACE = {1: 'Humano', 2: 'Bangaa', 3: 'Nu Mou', 4: 'Viera', 5: 'Moogle'}
cls = lambda cid: '%s %s' % (job_pt(cid), RACE.get(v3[F2.job(cid) + 4], ''))
ids = F2.ability_ids()

P = print
P('# Notas da Fase 2 (v3)\n')
P('O que muda do patch v2 (Fase 0) para o v3. Gerado por `tools/fase2_notes.py` a partir das duas ROMs e de `balance/fase2_design.py`.\n')
P('## Afinidades elementais (novo)\n')
P('Cada classe teme um elemento (dano x1,5) e resiste a outro (dano x0,5). Valores medidos no emulador.')
P('Unidades que você já tem recebem a afinidade quando mudam de classe; recrutas novos já vêm com ela.\n')
P('| Classe | Teme (x1,5) | Resiste (x0,5) |\n|---|---|---|')
for cid, (w, r) in sorted(D.AFFINITY.items(), key=lambda x: (v3[F2.job(x[0]) + 4], x[0])):
    P('| %s | %s | %s |' % (cls(cid), w, r))
P('\nO Ilusionista (Humano e Nu Mou), o Mago Temporal Moogle, a Maga Branca Viera e a Arqueira Viera ficam sem afinidade: viram classes novas na Fase 3.\n')
P('## Habilidades novas\n')
P('Cada uma tem ID, nome e descrição próprios. Ela ocupa o lugar de uma habilidade fraca só na classe indicada: o mesmo item ensina, com o mesmo custo de AP. As outras classes que usavam a habilidade antiga continuam com ela.\n')
P('| Habilidade | Classe | No lugar de | Efeito | MP |\n|---|---|---|---|---|')
nid = F2.ABIL_FREE0
for s in D.NEW_SKILLS:
    a = F2.abil(nid)
    eff = {'quebra': 'golpe com a arma + dissipa bônus', 'grito': 'Reforço nos aliados ao redor', 'sujo': 'golpe com metade do dano + Cegueira',
           'desafio': 'Fúria nas unidades ao redor (cuidado com aliados)', 'flecha': 'flecha com dano + Lento'}[s['key']]
    P('| %s | %s | %s | %s | %d |' % (abil_pt(v3, nid), ', '.join(cls(c) for c in s['cls']), abil_pt(v2, ids[s['old']]), eff, v3[a + 4]))
    nid += 1
P('\n## Habilidades alteradas\n')
P('| Habilidade | Classe | Mudança |\n|---|---|---|')
for e in D.EDIT_SKILLS:
    P('| %s | %s | %s |' % (abil_pt(v3, ids[e['name']]), e['cls'], e['what']))
P('\n## Classes\n')
P('| Classe | Mudança |\n|---|---|')
for cid, ed in D.CLASS_EDITS.items():
    parts = []
    for k, v in ed.items():
        off = dict(mov=0x28, g_atk=0x23, g_def=0x24)[k]
        a0, a1 = v2[F2.job(cid) + off], v3[F2.job(cid) + off]
        parts.append(({'mov': 'Movimento %d → %d', 'g_atk': 'crescimento de ATK %.1f → %.1f', 'g_def': 'crescimento de DEF %.1f → %.1f'}[k] %
                      ((a0, a1) if k == 'mov' else (a0 / 10, a1 / 10))).replace('.', ','))
    P('| %s | %s |' % (cls(cid), '; '.join(parts)))
for cid, reqs in D.REQUIREMENTS.items():
    P('| %s | requisito: %s |' % (cls(cid), ' + '.join('%d habilidade(s) de %s' % (n, job_pt(c)) for c, n in reqs)))
P('\n## Itens\n')
P('| Item | Grupo | Mudança | Loja | Preço |\n|---|---|---|---|---|')
for idx, ed in D.ITEM_EDITS.items():
    a = F2.ITEM + 0x20 * idx; m = v3[a + 0x0C]
    st = [n for bit, n in ((0x10, '1'), (0x20, '2'), (0x40, '3')) if m & bit]
    loja = ('estágio ' + '+'.join(st)) if st else 'não vende'
    P('| %s | %s | %s | %s | %s |' % (item_pt(idx), ed['family'], ed['note'], loja, u16(v3, a + 4) if st else '—'))
P('\nEstágios da loja: 1 = desde o começo; 2 e 3 = liberados com o avanço da história.')
