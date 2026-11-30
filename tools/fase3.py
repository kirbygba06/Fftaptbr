# -*- coding: utf-8 -*-
"""Fase 3: 5 classes novas (plano B) a partir de balance/fase3_design.py, sobre a ROM de 32 MB da Fase 2.
Roda como `extra` de fase2.apply, para usar a mesma infraestrutura de nomes (tabela de menus movida) e descrições (banco 17).
Infraestrutura nova desta fase:
  conjuntos de comando  tabela 0x6E6DBC (74 entradas de 4 B: nome no menu, id da descrição; 11 ponteiros) -> SET_NEW, capacidade 256
Os nomes e as descrições das classes vão na tradução (FFTA_F3=1, tools/f3_text.py), porque usam índices que já existem."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'balance'))
import fase2 as F2
import fase3_design as D
import fase2_design as D2

GBA = 0x08000000
SET_OLD, SET_N, SET_NEW, SET_CAP = 0x6E6DBC, 74, 0x1044000, 256
SET_NAME_PX = 82                      # mesmo limite de build_patch.SKILLSET_MAX_PX
SET_POOL = 0x1060000                  # strings dos nomes de conjunto
MOVED_NAME0 = 1500                    # nomes de habilidade movidos vão para a tabela de menus a partir deste índice
# O nome do conjunto é lido como 1 byte (testado: 0x304 aparecia como a entrada 4, "Opções"). Os índices baixos livres: o nome do
# conjunto 17 (só os dois Ilusionistas o usavam), o de Mirar: Pernas (nenhuma classe usa depois da Fase 3) e os de habilidades
# cujo nome é movido para um índice alto (o nome de habilidade nas listas de raça e no registro é de 16 bits).
FREE_LOW = [191]                      # + 117 (nome do conjunto 17) quando as duas vagas de Ilusionista viram classes novas
WITH_OPTIONAL = False                 # make_fase3 --com-erudito
MENU_CHANGED = set()                  # preenchido por build(): entradas da tabela de menus alteradas de propósito
u16 = lambda r, a: struct.unpack_from('<H', r, a)[0]
u32 = lambda r, a: struct.unpack_from('<I', r, a)[0]
J = F2.job; A = F2.abil


def set_refs(r):
    return [a for a in range(0, 0x1000000, 4) if u32(r, a) == GBA + SET_OLD]


def next_free_abil(r):
    i = F2.ABIL_FREE0
    while r[A(i):A(i) + F2.ABIL_REC] != bytes(F2.ABIL_REC): i += 1
    return i


def next_free_req(r):
    i = F2.REQ_N
    while r[F2.REQ_NEW + 4 * i:F2.REQ_NEW + 4 * i + 4] != bytes(4): i += 1
    return i


def put_req(r, cid, reqs, rows, label):
    i = next_free_req(r); e = bytearray(4)
    for k, (c, n) in enumerate(reqs): e[2 * k] = c + 1; e[2 * k + 1] = n
    if not reqs: i = 0                                    # 0 = sem requisito
    else: r[F2.REQ_NEW + 4 * i:F2.REQ_NEW + 4 * i + 4] = e
    old = r[J(cid) + 0x30]; r[J(cid) + 0x30] = i
    rows.append(dict(modulo='fase3', alvo='classe %d' % cid, campo='requisito', antes=old, depois='%d %s' % (i, e.hex(' ')), nota=label))


def build(r, rows, names, descs):
    assert u32(r, F2.REQ_REFS[0]) == GBA + F2.REQ_NEW, 'a Fase 3 precisa da tabela de requisitos movida (módulo requisitos da Fase 2)'
    refs = set_refs(r)
    assert len(refs) == 11, ('ponteiros da tabela de conjuntos', [hex(x) for x in refs])
    F2.relocate(r, SET_OLD, SET_N, 4, SET_NEW, SET_CAP, refs)
    nset = SET_N
    nid = next_free_abil(r)
    from build_patch import enc, px_width
    CL = D.active(WITH_OPTIONAL)
    low = list(FREE_LOW) + ([117] if any(c['key'] == 'eru' for c in CL) else []); moved = 0; pool = bytearray()
    def low_name():
        nonlocal moved
        if low: return low.pop(0)
        # move o nome da habilidade em uso com o menor índice >= 179 para um índice alto
        for n in range(179, 256):
            hits = [(race, p) for race in range(24) for p in range(512) if u16(r, F2.race_list(r, race) + 8 * p) == n]
            if not hits: continue
            hi = MOVED_NAME0 + moved; moved += 1
            struct.pack_into('<I', r, F2.MENU_NEW + 4 * hi, u32(r, F2.MENU_NEW + 4 * n))
            for race, p in hits: struct.pack_into('<H', r, F2.race_list(r, race) + 8 * p, hi)
            for aid in range(F2.ABIL_CAP if hasattr(F2, 'ABIL_CAP') else 1024):
                if u16(r, A(aid)) == n: struct.pack_into('<H', r, A(aid), hi)
            rows.append(dict(modulo='fase3', alvo='nome de menu %d' % n, campo='movido', antes=n, depois=hi, nota='libera um índice < 256 para nome de conjunto'))
            return n
        raise RuntimeError('sem índice baixo livre')
    for c in CL:
        cid = c['slot']; j = J(cid); before = bytes(r[j:j + 0x34])
        assert r[j + 4] == c['race'], (cid, r[j + 4])
        struct.pack_into('<H', r, j, D.NAME_IDX[c['key']])                       # nome (tabela de nomes; o texto vem da tradução)
        b = J(c['base']); r[j + 0x07:j + 0x10] = r[b + 0x07:b + 0x10]             # sprite, +0x09, paleta, retrato da classe base
        r[j + 0x0B] = c['palette']
        if c['stats_from']:
            s = J(c['stats_from']); r[j + 0x16:j + 0x2B] = r[s + 0x16:s + 0x2B]   # SRes, atributos, crescimento, Mov, Salto, Evade
        for k, v in c['stat_mods'].items():
            off = dict(g_hp=0x20, g_atk=0x23, g_def=0x24, mov=0x28)[k]
            r[j + off] = v if k == 'mov' else r[j + off] + round(v * 10)
        if c['equip_from']: r[j + 0x2D] = r[J(c['equip_from']) + 0x2D]
        struct.pack_into('<I', r, j + 0x12, D2.affinity_word(*c['affinity']))
        # conjunto de comando: nome e descrição novos
        si = D.SET_REUSE.get(c['key'])
        if si is None: si = nset; nset += 1
        set_name_idx = low_name(); MENU_CHANGED.add(set_name_idx)
        nm = c['set_name']; assert px_width(r, nm) <= SET_NAME_PX, nm
        struct.pack_into('<I', r, F2.MENU_NEW + 4 * set_name_idx, GBA + SET_POOL + len(pool)); pool += enc(nm, 2 if ' ' in nm else 1)
        descs.append(c['set_desc']); set_desc_id = F2.NEW_DESC0 + len(descs) - 1
        struct.pack_into('<BBH', r, SET_NEW + 4 * si, set_name_idx, 0, set_desc_id)
        r[j + 0x10] = si
        put_req(r, cid, c['req'], rows, c['pt'])
        # habilidades: cada posição de ação (tipo 1) da faixa recebe uma habilidade nova, na ordem do kit
        race = r[j + 4]; L = F2.race_list(r, race)
        pos = [p for p in range(r[j + 0x2E], r[j + 0x2F] + 1) if r[L + 8 * p + 6] == 1]
        assert len(pos) == len(c['kit']), (c['pt'], len(pos), len(c['kit']))
        for p, s in zip(pos, c['kit']):
            a_rec = L + 8 * p
            _, _, old_id, t, ap = struct.unpack_from('<HHHBB', r, a_rec)
            rec = bytearray(r[A(s['t']):A(s['t']) + F2.ABIL_REC])
            names.append(s['pt']); name_idx = F2.MENU_N + len(names) - 1
            descs.append(s['desc']); desc_id = F2.NEW_DESC0 + len(descs) - 1
            struct.pack_into('<H', rec, 0, name_idx)
            rec[3] = r[A(old_id) + 3]                                              # AP da habilidade que estava na posição
            if s['eff'] is not None:
                fx = [D.FX[k][0] for k in s['eff']] + [1] * (4 - len(s['eff'])); rec[0xC:0x10] = bytes(fx)
            if s['elem'] is not None: rec[2] = D.ELEM_ID[s['elem']]
            for k, off in (('mp', 4), ('rng', 6), ('vrng', 7), ('area', 9), ('varea', 0xA), ('power', 0xB)):
                if k in s['rom']: rec[off] = s['rom'][k]
            if s['anim'] is not None: struct.pack_into('<H', rec, 0x14, s['anim'])
            assert r[A(nid):A(nid) + F2.ABIL_REC] == bytes(F2.ABIL_REC)
            r[A(nid):A(nid) + F2.ABIL_REC] = rec
            struct.pack_into('<HHHBB', r, a_rec, name_idx, desc_id, nid, t, ap)
            s['_id'] = nid
            rows.append(dict(modulo='fase3', alvo='ID %d %s' % (nid, s['pt']), campo='habilidade de %s' % c['pt'],
                             antes='pos %d (antes ID %d)' % (p, old_id), depois='+'.join(s['eff'] or ['(efeitos do template %d)' % s['t']]),
                             nota='nome %d, descrição %d' % (name_idx, desc_id), registro=rec.hex(' ')))
            nid += 1
        c['_set'] = si
        rows.append(dict(modulo='fase3', alvo='classe %d' % cid, campo=c['pt'], antes=before.hex(' '), depois=bytes(r[j:j + 0x34]).hex(' '),
                         nota='conjunto %d (%s); requisito %s' % (si, c['set_name'], c['req'])))
    for cid, reqs in D.REQ_FIX.items(): put_req(r, cid, reqs, rows, 'requisito corrigido')
    r[SET_POOL:SET_POOL + len(pool)] = pool


def f3_text(with_optional=False):
    """Textos para a tradução (tools/f3_text.py): nomes das classes (tabela de nomes) e descrições (banco 0x540368)."""
    sys.path.insert(0, HERE)
    from dialogue_misc import MISC
    from dialogue_classdesc import CD
    cur = {**MISC[0x540368], **CD}
    PT = {1: 'Soldado', 7: 'Mago Negro', 19: 'Mago Branco', 20: 'Mago Negro', 35: 'Animista', 27: 'Esgrimista'}
    names, cdesc = {}, {}
    for c in D.active(with_optional):
        names[D.NAME_IDX[c['key']]] = c['pt']
        t = '[%s]%s' % (c['abbr'], c['desc'])
        if c['req']:
            t += '\f' + ('Requisito:' if len(c['req']) == 1 else 'Requisitos:') + ''.join('\nHab. A de %s x%d' % (PT[k], n) for k, n in c['req'])
        cdesc[D.NAME_IDX[c['key']] - 1] = t
    for i, reps in D.DESC_FIX.items():
        t = cur[i]
        for a, b in reps:
            assert a in t, (i, a, t); t = t.replace(a, b)
        cdesc[i] = t
    return names, cdesc
