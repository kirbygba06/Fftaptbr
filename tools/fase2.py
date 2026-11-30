# -*- coding: utf-8 -*-
"""Fase 2: aplica balance/fase2_design.py sobre a ROM de 32 MB (saída do expand32).

Infraestrutura nova (feita uma vez, serve para a Fase 3):
  nomes       tabela de menus (0x720D40, 767 entradas, 6 ponteiros) -> MENU_NEW, capacidade 2048. Nome de habilidade nova = índice 767+
  descrições  banco 17 (descrições de habilidade, ids 105-477) recopiado para DESC_NEW com entradas a mais no fim; a 11ª faixa da
              tabela de faixas de texto (0x37145C, livre e já percorrida pelo laço em 0x0801ABC0) passa a mapear os ids 1616+
              para o banco 17 a partir do índice 373. Descrição de habilidade nova = id 1616+
  requisitos  tabela 0x6E6BF4 (20 entradas, 2 ponteiros) -> REQ_NEW, capacidade 256
Uso: from fase2 import apply; r32_novo, relatorio = apply(r32, modulos)"""
import os, sys, struct, csv
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'balance'))
import fase2_design as D

GBA = 0x08000000
ABIL = 0x1000000; ABIL_REC = 0x1C; ABIL_FREE0 = 347
JOB = 0x1008000                       # base-0x34: classe de ID i em JOB + 0x34*(i+1)
RACE_PTRS = 0x6DF4D4
MENU_OLD, MENU_N, MENU_NEW, MENU_CAP = 0x720D40, 767, 0x1030000, 2048
MENU_REFS = [0x165E4, 0x3EF04, 0x3954D8, 0x3954F4, 0x395510, 0x39552C, 0x397DBC]   # 0x397DBC: tabela de idiomas
REQ_OLD, REQ_N, REQ_NEW, REQ_CAP = 0x6E6BF4, 20, 0x1032000, 256
REQ_REFS = [0x6434C, 0xCC470]
DESC_PTR = 0x1701C                    # ponteiro do banco 17 (getter do slot inglês em 0x08016FC8)
DESC_NEW = 0x1033000                  # até 64 KB (offsets u16)
DESC_N = 373                          # entradas originais (ids 105..477)
RANGE_SLOT = 0x37145C                 # 11ª entrada da tabela de faixas: (banco u8, 0, primeiro u16, último u16, 0 u16)
NEW_DESC0 = 1616                      # primeiro id livre (a última faixa original termina em 1615)
TEXT_POOL = 0x1050000                 # strings dos nomes novos
ITEM = 0x6E0BD0
TEACH = 0x6E3AD0
u16 = lambda r, a: struct.unpack_from('<H', r, a)[0]
u32 = lambda r, a: struct.unpack_from('<I', r, a)[0]


def job(i): return JOB + 0x34 * (i + 1)
def abil(i): return ABIL + ABIL_REC * i


def ability_ids():
    sys.path.insert(0, os.path.join(ROOT, 'balance'))
    from romdata import abilities
    return {a['name']: a['idx'] for a in abilities()}


# ------------------------------------------------------------------ infraestrutura
def relocate(r, old, n, rec, new, cap, refs, fill=0):
    for ref in refs: assert u32(r, ref) == GBA + old, ('ponteiro inesperado', hex(ref), hex(u32(r, ref)))
    r[new:new + cap * rec] = r[old:old + n * rec] + bytes([fill]) * (rec * (cap - n))
    for ref in refs: struct.pack_into('<I', r, ref, GBA + new)


def desc_bank_append(r, texts, code01):
    """Recopia o banco 17 com len(texts) entradas novas no fim e liga a faixa de ids NEW_DESC0+ a ele."""
    from dialogue import enc_dlg
    b = u32(r, DESC_PTR) - GBA
    offs = list(struct.unpack_from('<%dH' % DESC_N, r, b))
    assert u16(r, b + 2 * DESC_N) == 0xFFFF, 'terminador do banco 17 não encontrado'
    starts = sorted(set(offs)); body_start = 2 * (DESC_N + 1)
    end = max(offs)
    while r[b + end] != 0 or r[b + end + 1] != 0: end += 1          # fim da última entrada (texto termina em 00)
    end += 1
    old_body = bytes(r[b + body_start:b + end])
    n2 = DESC_N + len(texts)
    hdr = 2 * (n2 + 1); shift = hdr - body_start
    out = bytearray(hdr) + old_body
    for i, o in enumerate(offs): struct.pack_into('<H', out, 2 * i, o + shift)
    # formato de uma descrição: 28 18 + texto + 40 61 40 63 00 (copiado das entradas existentes)
    e0 = offs[0]; assert r[b + e0:b + e0 + 2] == b'\x28\x18', r[b + e0:b + e0 + 4].hex()
    for k, t in enumerate(texts):
        if len(out) % 2: out += b'\0'
        struct.pack_into('<H', out, 2 * (DESC_N + k), len(out))
        out += b'\x28\x18' + enc_dlg(t, code01) + b'\x40\x61\x40\x63\x00'
    struct.pack_into('<H', out, 2 * n2, 0xFFFF)
    assert len(out) < 0x10000, 'banco 17 passou de 64 KB'
    r[DESC_NEW:DESC_NEW + len(out)] = out
    struct.pack_into('<I', r, DESC_PTR, GBA + DESC_NEW)
    # faixa: ids NEW_DESC0.. -> banco 17, índice = id - first; first = NEW_DESC0 - DESC_N
    assert r[RANGE_SLOT:RANGE_SLOT + 8] == bytes(8), 'a 11ª faixa não está livre'
    struct.pack_into('<BBHHH', r, RANGE_SLOT, 17, 0, NEW_DESC0 - DESC_N, NEW_DESC0 + 999, 0)
    return len(out)


def race_list(r, race):
    return u32(r, RACE_PTRS + 4 * race) - GBA


def find_pos(r, cls_id, abil_id):
    """Posição (na lista da raça) da habilidade dentro da faixa da classe."""
    j = job(cls_id); race = r[j + 4]; L = race_list(r, race)
    for p in range(r[j + 0x2E], r[j + 0x2F] + 1):
        if u16(r, L + 8 * p + 4) == abil_id and r[L + 8 * p + 6] == 1: return race, L, p
    raise KeyError((cls_id, abil_id))


# ------------------------------------------------------------------ módulos
def mod_afinidades(r, rows):
    for cid, (w, s) in D.AFFINITY.items():
        a = job(cid) + 0x12; old = u32(r, a); new = D.affinity_word(w, s)
        assert old == 0x1249248, (cid, hex(old))
        struct.pack_into('<I', r, a, new)
        rows.append(dict(modulo='afinidades', alvo='classe %d' % cid, campo='+0x12', antes='normal em tudo', depois='teme %s, resiste %s' % (w, s)))


def mod_requisitos(r, rows):
    relocate(r, REQ_OLD, REQ_N, 4, REQ_NEW, REQ_CAP, REQ_REFS)
    nxt = REQ_N
    for cid, reqs in D.REQUIREMENTS.items():
        e = bytearray(4)
        for k, (c, n) in enumerate(reqs): e[2 * k] = c + 1; e[2 * k + 1] = n
        old_i = r[job(cid) + 0x30]; old = bytes(r[REQ_NEW + 4 * old_i:REQ_NEW + 4 * old_i + 4])
        r[REQ_NEW + 4 * nxt:REQ_NEW + 4 * nxt + 4] = e; r[job(cid) + 0x30] = nxt
        rows.append(dict(modulo='requisitos', alvo='classe %d' % cid, campo='+0x30', antes='%d %s' % (old_i, old.hex(' ')), depois='%d %s' % (nxt, e.hex(' '))))
        nxt += 1


def mod_habilidades(r, rows, names, descs):
    ids = ability_ids()
    nid = ABIL_FREE0
    for s in D.NEW_SKILLS:
        old_id = ids[s['old']]
        assert r[abil(nid):abil(nid) + ABIL_REC] == bytes(ABIL_REC), 'ID %d não está livre' % nid
        rec = bytearray(r[abil(s['t']):abil(s['t']) + ABIL_REC])
        old = r[abil(old_id):abil(old_id) + ABIL_REC]
        name_idx = MENU_N + len(names); desc_id = NEW_DESC0 + len(descs)
        names.append(s['pt']); descs.append(s['desc'])
        struct.pack_into('<H', rec, 0, name_idx)
        rec[3] = old[3]                                         # AP da antiga
        fx = [D.FX[k][0] for k in s['eff']] + [1] * (4 - len(s['eff'])); rec[0xC:0x10] = bytes(fx)
        for k, pos in (('mp', 4), ('rng', 6), ('vrng', 7), ('area', 9), ('varea', 0xA), ('power', 0xB), ('elem', 2)):
            if k in s['rom']: rec[pos] = s['rom'][k]
        struct.pack_into('<H', rec, 0x14, s['anim'])
        rec[0x16:0x18] = r[abil(s['msg']) + 0x16:abil(s['msg']) + 0x18]   # mensagem curta de batalha de uma habilidade com o mesmo efeito
        r[abil(nid):abil(nid) + ABIL_REC] = rec
        where = []
        for cid in s['cls']:
            race, L, p = find_pos(r, cid, old_id)
            a = L + 8 * p
            n_old, d_old, _, t, ap = struct.unpack_from('<HHHBB', r, a)
            struct.pack_into('<HHHBB', r, a, name_idx, desc_id, nid, t, ap)
            where.append('classe %d raça %d pos %d' % (cid, race, p))
        s['_id'] = nid
        rows.append(dict(modulo='habilidades', alvo='ID %d %s' % (nid, s['pt']), campo='nova', antes=s['old'], depois='+'.join(s['eff']),
                         nota='; '.join(where) + '; nome %d, descrição %d' % (name_idx, desc_id), registro=rec.hex(' ')))
        nid += 1
    for e in D.EDIT_SKILLS:
        i = ids[e['name']]; a = abil(i); before = bytes(r[a:a + ABIL_REC]); rec = bytearray(before)
        ro = e.get('rom', {})
        for k, pos in (('area', 9), ('varea', 0xA), ('mp', 4), ('power', 0xB)):
            if k in ro: rec[pos] = ro[k]
        if 'eff' in e:
            fx = [D.FX[k][0] for k in e['eff']] + [1] * (4 - len(e['eff'])); rec[0xC:0x10] = bytes(fx)
        if 'anim' in e: struct.pack_into('<H', rec, 0x14, e['anim'])
        if 'power_mult' in e: rec[0xB] = min(255, round(rec[0xB] * e['power_mult']))
        r[a:a + ABIL_REC] = rec
        rows.append(dict(modulo='habilidades', alvo='ID %d %s' % (i, e['name']), campo='editada', antes=before.hex(' '), depois=rec.hex(' '), nota=e['what']))


def mod_classes(r, rows):
    F = dict(mov=0x28, jmp=0x29, g_atk=0x23, g_def=0x24)
    for cid, ed in D.CLASS_EDITS.items():
        for k, v in ed.items():
            a = job(cid) + F[k]; old = r[a]
            new = v if k in ('mov', 'jmp') else old + round(v * 10)
            r[a] = new
            rows.append(dict(modulo='classes', alvo='classe %d' % cid, campo=k, antes=old, depois=new))


def mod_itens(r, rows):
    F = dict(pow=0x12, spd=0x14)
    for idx, ed in D.ITEM_EDITS.items():
        a = ITEM + 0x20 * idx; before = bytes(r[a:a + 0x20])
        if 'mask' in ed: r[a + 0x0C] = ed['mask']
        if 'price' in ed: struct.pack_into('<HH', r, a + 4, ed['price'], ed['price'] // 2)
        if 'fx' in ed: r[a + 0x1A:a + 0x1D] = bytes(ed['fx'])
        for k, off in F.items():
            if k in ed: r[a + off] = ed[k] & 0xFF
        assert u16(r, a + 4) > 0 or not (r[a + 0x0C] & 0x70), 'item à venda sem preço: %d' % idx
        rows.append(dict(modulo='itens', alvo='item %d' % idx, campo=ed['family'], antes=before.hex(' '), depois=bytes(r[a:a + 0x20]).hex(' '), nota=ed['note']))


MODULES = ['afinidades', 'requisitos', 'habilidades', 'classes', 'itens']


def apply(r32, modules=MODULES, extra=None):
    """extra: função(r, rows, names, descs) chamada depois dos módulos (a Fase 3 usa para pôr os textos dela na mesma infraestrutura)."""
    from build_patch import code01, enc, px_width, ABILITY_MAX_PX
    r = bytearray(r32); rows = []
    # infraestrutura de texto (sempre)
    relocate(r, MENU_OLD, MENU_N, 4, MENU_NEW, MENU_CAP, MENU_REFS)
    names, descs = [], []
    if 'afinidades' in modules: mod_afinidades(r, rows)
    if 'requisitos' in modules: mod_requisitos(r, rows)
    if 'habilidades' in modules: mod_habilidades(r, rows, names, descs)
    if 'classes' in modules: mod_classes(r, rows)
    if 'itens' in modules: mod_itens(r, rows)
    if extra: extra(r, rows, names, descs)
    # nomes novos (tabela de menus movida) e descrições novas (banco 17 estendido)
    pool = bytearray()
    for k, n in enumerate(names):
        n, mx = (n if isinstance(n, tuple) else (n, ABILITY_MAX_PX))
        n = n.replace('-', '|')                     # glifo do hífen nos menus
        assert px_width(r, n) <= mx, 'nome largo demais: %s (%dpx)' % (n, px_width(r, n))
        s = enc(n, 2 if ' ' in n else 1)
        struct.pack_into('<I', r, MENU_NEW + 4 * (MENU_N + k), GBA + TEXT_POOL + len(pool)); pool += s
    r[TEXT_POOL:TEXT_POOL + len(pool)] = pool
    size = desc_bank_append(r, descs, code01)
    rows.append(dict(modulo='texto', alvo='banco 17', campo='descrições', antes='%d entradas' % DESC_N, depois='%d entradas, %d bytes' % (DESC_N + len(descs), size)))
    return bytes(r), rows


def validate(r32_in, r32_out, menu_changed=()):
    """menu_changed: índices da tabela de menus alterados de propósito (Fase 3: nomes de conjunto)."""
    errs = []
    if u32(r32_out, MENU_REFS[0]) != GBA + MENU_NEW: errs.append('menu')
    bad = [i for i in range(MENU_N) if i not in menu_changed and u32(r32_out, MENU_NEW + 4 * i) != u32(r32_in, MENU_OLD + 4 * i)]
    if bad: errs.append('cópia do menu: %s' % bad[:10])
    olds = {GBA + MENU_OLD, GBA + REQ_OLD}
    left = [hex(a) for a in range(0, 0x1000000, 4) if u32(r32_out, a) in olds]
    if left: errs.append('ponteiros antigos restantes: %s' % left[:10])
    return errs
