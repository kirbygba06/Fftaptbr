# -*- coding: utf-8 -*-
"""Fase 4 (plano A): classes novas com ID próprio (balance/fase4_design.py), sem tirar nenhuma classe.
Roda como `extra` de fase2.apply (mesma infraestrutura de nomes e descrições de habilidade).
  - tabela de conjuntos de comando movida (como na Fase 3) e conjuntos novos com nome em índice de menu < 256
  - registro de classe novo em cada índice (cópia da classe base + campos próprios)
  - habilidades novas em posições novas no fim da lista da raça; cada posição ganha um item que a ensina (par acrescentado
    na entrada de ensino de uma arma que a classe pode equipar e que esteja à venda)
  - requisito novo; ganchos em código (asm_hooks)"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'balance'))
import fase2 as F2, fase3 as F3, asm_hooks as H, motor as M
import fase4_design as D
import fase2_design as D2

GBA = 0x08000000
EQUIP = 0x6E0B44
u16 = lambda r, a: struct.unpack_from('<H', r, a)[0]
u32 = lambda r, a: struct.unpack_from('<I', r, a)[0]
A = F2.abil
JI = lambda i: F2.JOB + 0x34 * i                       # registro pelo índice (ID + 1)
MENU_CHANGED = set()
TEACH_LOG = []


def teach_candidates(r, rec):
    """Itens que a classe pode equipar, à venda, com entrada de ensino com vaga: armas primeiro (por preço), depois o resto."""
    mask = u32(r, EQUIP + 4 * rec[0x2D])
    weap, other = [], []
    for i in range(1, 376):
        a = F2.ITEM + 0x20 * i; t = r[a + 8]; e = r[a + 0x1D]
        if not (1 <= t <= 29) or not (mask >> (t - 1)) & 1 or not e: continue
        if not (r[a + 0x0C] & 0x70) or u16(r, a + 4) == 0: continue      # só itens vendidos em loja
        (weap if t <= 19 else other).append((u16(r, a + 4), i, e))
    return sorted(weap), sorted(other)


ITEM_USES = {}


def add_pair(r, entry, cls_index, pos):
    a = F2.TEACH + 20 * entry; n = r[a]
    if n >= 9: return False
    r[a + 2 + 2 * n] = cls_index; r[a + 3 + 2 * n] = pos; r[a] = n + 1
    return True


def build(r, rows, names, descs):
    H.check_orig(r)
    assert u32(r, F2.REQ_REFS[0]) == GBA + F2.REQ_NEW, 'precisa da tabela de requisitos movida (Fase 2)'
    refs = F3.set_refs(r); assert len(refs) == 11
    F2.relocate(r, F3.SET_OLD, F3.SET_N, 4, F3.SET_NEW, F3.SET_CAP, refs)
    nset = F3.SET_N; nid = F3.next_free_abil(r)
    from build_patch import enc, px_width
    low = list(F3.FREE_LOW); moved = 0; pool = bytearray()

    def low_name():
        nonlocal moved
        if low: return low.pop(0)
        for n in range(179, 256):
            hits = [(race, p) for race in range(24) for p in range(512) if u16(r, F2.race_list(r, race) + 8 * p) == n]
            if not hits: continue
            hi = F3.MOVED_NAME0 + moved; moved += 1
            struct.pack_into('<I', r, F2.MENU_NEW + 4 * hi, u32(r, F2.MENU_NEW + 4 * n))
            for race, p in hits: struct.pack_into('<H', r, F2.race_list(r, race) + 8 * p, hi)
            for aid in range(1024):
                if u16(r, A(aid)) == n: struct.pack_into('<H', r, A(aid), hi)
            rows.append(dict(modulo='fase4', alvo='nome de menu %d' % n, campo='movido', antes=n, depois=hi))
            return n
        raise RuntimeError('sem índice baixo livre')

    for c in D.CLASSES:
        ci = c['index']; j = JI(ci)
        assert r[j:j + 0x34] == bytes(0x34), 'índice %d ocupado' % ci
        b = JI(c['base'] + 1)
        r[j:j + 0x34] = r[b:b + 0x34]                                   # cópia integral da classe base
        assert r[j + 4] == D.RACE_OF[c['key']], (c['pt'], r[j + 4])
        struct.pack_into('<H', r, j, D.NAME_IDX[c['key']])
        r[j + 0x0B] = c['palette']
        if c.get('stats_from'):
            s = JI(c['stats_from'] + 1); r[j + 0x16:j + 0x2B] = r[s + 0x16:s + 0x2B]
        for k, v in c['stat_mods'].items():
            off = dict(g_hp=0x20, g_atk=0x23, g_def=0x24, mov=0x28)[k]
            r[j + off] = v if k == 'mov' else r[j + off] + round(v * 10)
        if c.get('equip_from'): r[j + 0x2D] = r[JI(c['equip_from'] + 1) + 0x2D]
        struct.pack_into('<I', r, j + 0x12, D2.affinity_word(*c['affinity']))
        # conjunto novo
        si = nset; nset += 1
        nm = c['set_name']; assert px_width(r, nm) <= F3.SET_NAME_PX, nm
        set_name_idx = low_name(); MENU_CHANGED.add(set_name_idx)
        struct.pack_into('<I', r, F2.MENU_NEW + 4 * set_name_idx, GBA + F3.SET_POOL + len(pool)); pool += enc(nm, 2 if ' ' in nm else 1)
        descs.append(c['set_desc']); set_desc_id = F2.NEW_DESC0 + len(descs) - 1
        struct.pack_into('<BBH', r, F3.SET_NEW + 4 * si, set_name_idx, 0, set_desc_id)
        r[j + 0x10] = si
        # requisito
        if c['req']:
            qi = F3.next_free_req(r); e = bytearray(4)
            for k, (cid, n) in enumerate(c['req']): e[2 * k] = cid + 1; e[2 * k + 1] = n
            r[F2.REQ_NEW + 4 * qi:F2.REQ_NEW + 4 * qi + 4] = e; r[j + 0x30] = qi
        else: r[j + 0x30] = 0
        # habilidades: posições novas no fim da lista da raça
        race = r[j + 4]; L = F2.race_list(r, race)
        if race == 1: p0 = c['pos0']                         # Humano: 142 (e as virtuais 144+)
        else: p0 = 1 + max(q for q in range(H.VPOS0) if r[L + 8 * q:L + 8 * q + 8] != bytes(8))   # primeira livre da raça
        p1 = p0 + len(c['kit']) - 1
        assert p1 < (H.VPOS_END if race == 1 else H.VPOS0), (c['pt'], p1)
        for p in range(p0, p1 + 1): assert r[L + 8 * p:L + 8 * p + 8] == bytes(8), (c['pt'], 'posição ocupada', p)
        r[j + 0x2E] = p0; r[j + 0x2F] = p1
        weap, other = teach_candidates(r, r[j:j + 0x34]); used = []
        for k, s in enumerate(c['kit']):
            p = p0 + k; ap = D.AP_TIERS[k]
            rec = bytearray(r[A(s['t']):A(s['t']) + F2.ABIL_REC])
            names.append(s['pt']); name_idx = F2.MENU_N + len(names) - 1
            descs.append(s['desc']); desc_id = F2.NEW_DESC0 + len(descs) - 1
            struct.pack_into('<H', rec, 0, name_idx); rec[3] = ap
            if s['eff'] is not None:
                fx = [D.FX[x][0] for x in s['eff']] + [1] * (4 - len(s['eff'])); rec[0xC:0x10] = bytes(fx)
            if s['elem'] is not None: rec[2] = D.F3.ELEM_ID[s['elem']]
            for kk, off in (('mp', 4), ('rng', 6), ('vrng', 7), ('area', 9), ('varea', 0xA), ('power', 0xB)):
                if kk in s['rom']: rec[off] = s['rom'][kk]
            if s['anim'] is not None: struct.pack_into('<H', rec, 0x14, s['anim'])
            assert r[A(nid):A(nid) + F2.ABIL_REC] == bytes(F2.ABIL_REC)
            r[A(nid):A(nid) + F2.ABIL_REC] = rec
            struct.pack_into('<HHHBB', r, L + 8 * p, name_idx, desc_id, nid, 1, ap)
            # item que ensina: arma da classe na faixa de preço da posição (kit espalhado do barato ao caro), sem repetir
            # item nesta classe e preferindo itens que nenhuma outra classe nova usa; armadura/escudo só se faltar arma
            n = len(c['kit']); pick = None
            for cpool in (weap, other):
                if not cpool: continue
                tgt = round(k * (len(cpool) - 1) / max(1, n - 1))
                order = sorted(range(len(cpool)), key=lambda q: (cpool[q][1] in used, ITEM_USES.get(cpool[q][1], 0), abs(q - tgt)))
                for q in order:
                    price, item, entry = cpool[q]
                    if add_pair(r, entry, ci, p):
                        pick = (item, price); used.append(item); ITEM_USES[item] = ITEM_USES.get(item, 0) + 1; break
                if pick: break
            assert pick, ('nenhum item com vaga para', c['pt'], s['pt'])
            TEACH_LOG.append((c['pt'], s['pt'], pick[0], pick[1]))
            rows.append(dict(modulo='fase4', alvo='ID %d %s' % (nid, s['pt']), campo='habilidade de %s' % c['pt'],
                             antes='posição %d (nova)' % p, depois='+'.join(s['eff'] or ['(template %d)' % s['t']]),
                             nota='ensinada pelo item %d; nome %d, descrição %d' % (pick[0], name_idx, desc_id), registro=rec.hex(' ')))
            nid += 1
        # reação e suporte: entrada copiada de outra raça, posições logo depois do kit
        for rs in D.CLASS_RS[c['key']]:
            p = r[j + 0x2F] + 1; e = bytes.fromhex(D.RS[rs])
            assert p < H.VPOS0 and r[L + 8 * p:L + 8 * p + 8] == bytes(8), (c['pt'], rs, p)
            assert all(r[L + 8 * q + 4:L + 8 * q + 7] != e[4:7] for q in range(H.VPOS0)), ('repetida na raça', c['pt'], rs)
            r[L + 8 * p:L + 8 * p + 8] = e; r[j + 0x2F] = p
            k = len(c['kit']) - 1; pick = None
            for cpool in (weap, other):
                order = sorted(range(len(cpool)), key=lambda q: (cpool[q][1] in used, ITEM_USES.get(cpool[q][1], 0), -q))
                for q in order:
                    price, item, entry = cpool[q]
                    if add_pair(r, entry, ci, p):
                        pick = (item, price); used.append(item); ITEM_USES[item] = ITEM_USES.get(item, 0) + 1; break
                if pick: break
            assert pick, ('nenhum item com vaga para', c['pt'], rs)
            TEACH_LOG.append((c['pt'], rs, pick[0], pick[1]))
            rows.append(dict(modulo='fase4', alvo='posição %d' % p, campo='reação/suporte de %s' % c['pt'], antes='(vazio)',
                             depois=rs, nota='ensinada pelo item %d' % pick[0], registro=e.hex(' ')))
        rows.append(dict(modulo='fase4', alvo='classe índice %d' % ci, campo=c['pt'], antes='(vazio)', depois=bytes(r[j:j + 0x34]).hex(' '),
                         nota='conjunto %d; posições %d-%d; requisito %s' % (si, p0, p1, c['req'])))
    r[F3.SET_POOL:F3.SET_POOL + len(pool)] = pool
    # posições físicas emprestadas pelas virtuais: tira os pares de ensino que davam AP a elas (eram de entradas inativas)
    for e in range(400):
        a = F2.TEACH + 20 * e; n = r[a]
        if n > 9: continue
        pairs = [(r[a + 2 + 2 * k], r[a + 3 + 2 * k]) for k in range(n)]
        keep = [(ci, p) for ci, p in pairs if not (p in H.FILTER and r[JI(ci) + 4] == 1 and ci not in [c['index'] for c in D.CLASSES])]
        if keep != pairs:
            r[a + 2:a + 2 + 18] = bytes(18); r[a] = len(keep)
            for k, (ci, p) in enumerate(keep): r[a + 2 + 2 * k] = ci; r[a + 3 + 2 * k] = p
            rows.append(dict(modulo='fase4', alvo='ensino entrada %d' % e, campo='pares', antes=str(pairs), depois=str(keep),
                             nota='posição física emprestada a uma posição virtual'))
    M.apply(r, rows)                                          # mecânicas de motor (Fase 4.2)
    patches, info = H.build(F2.JOB, F2.REQ_NEW, F2.RACE_PTRS, [c['index'] for c in D.CLASSES], custom=M.custom_sites(r))
    for a, b in patches.items():
        r[a:a + len(b)] = b
        rows.append(dict(modulo='fase4', alvo='código %X' % a, campo='gancho', antes='', depois=b[:16].hex(' '), nota='%d bytes' % len(b)))


def f4_text():
    sys.path.insert(0, HERE)
    from dialogue_misc import MISC
    from dialogue_classdesc import CD
    cur = {**MISC[0x540368], **CD}
    PT = {1: 'Soldado', 7: 'Mago Negro', 19: 'Mago Branco', 20: 'Mago Negro', 35: 'Animista', 27: 'Esgrimista', 12: 'Guerreiro'}
    names, cdesc = {}, {}
    for c in D.CLASSES:
        names[D.NAME_IDX[c['key']]] = c['pt']
        t = '[%s]%s' % (c['abbr'], c['desc'])
        if c['req']:
            t += '\f' + ('Requisito:' if len(c['req']) == 1 else 'Requisitos:') + ''.join('\nHab. A de %s x%d' % (PT[k], n) for k, n in c['req'])
        cdesc[D.NAME_IDX[c['key']] - 1] = t
    for i, reps in D.DESC_FIX.items():
        t = cur[i]
        for a, b in reps:
            assert a in t; t = t.replace(a, b)
        cdesc[i] = t
    return names, cdesc
