# -*- coding: utf-8 -*-
"""Fase 0: expande a ROM para 32 MB e muda para a área nova as tabelas que vão crescer.
  habilidades  0x710E04 (347 registros de 28 B, 17 ponteiros no código)        -> 0x1000000, capacidade 1024
  classes      0x6E5464 (base-0x34; 116 registros de 52 B, 8 ponteiros)        -> 0x1008000, capacidade 256
  listas de habilidade por raça (24 listas, só a tabela de ponteiros 0x6DF4D4)  -> 0x100C000, 512 registros por lista
O resto da área nova (a partir de FREE_START) fica livre (0xFF).
Uso: python3 tools/expand32.py ROM_16MB_ENTRADA.gba ROM_32MB_SAIDA.gba [--envenenar]
  --envenenar: sobrescreve as tabelas antigas com 0xEE (teste: se o jogo funcionar igual, nenhum ponteiro ficou para trás)."""
import sys, struct

SIZE = 0x2000000
GBA = 0x08000000
ABIL_OLD, ABIL_N, ABIL_REC = 0x710E04, 347, 0x1C
JOB_OLD, JOB_N, JOB_REC = 0x6E5464, 116, 0x34          # o código aponta para base-0x34 (registro 0 = índice -1)
RACE_PTRS, RACE_N = 0x6DF4D4, 24
ABIL_NEW, ABIL_CAP = 0x1000000, 1024
JOB_NEW, JOB_CAP = 0x1008000, 256
RACE_NEW, RACE_CAP = 0x100C000, 512                    # registros de 8 B por lista
FREE_START = 0x1030000

ABIL_REFS = [0x24540, 0x248c4, 0x26b9c, 0x27e88, 0x27f20, 0x27ff8, 0x28220, 0x28340, 0x28b94, 0x28c88, 0xaaf6c, 0xb95a0,
             0xc6918, 0xc6d0c, 0xd07d8, 0x137ae8, 0x137de4]
JOB_REFS = [0xcbef0, 0xcc6e0, 0xcc73c, 0xcce94, 0x133b7c, 0x133bb0, 0x1344c4, 0x137dd0]
u32 = lambda r, a: struct.unpack_from('<I', r, a)[0]


def race_lists(rom):
    ptrs = [u32(rom, RACE_PTRS + 4 * i) - GBA for i in range(RACE_N)]
    out = []
    for i, p in enumerate(ptrs):
        nxt = ptrs[i + 1] if i + 1 < RACE_N else p + 0x70
        out.append((i, p, (nxt - p) // 8))
    return out


def expand(rom, poison=False):
    assert len(rom) == 0x1000000, 'esperava ROM de 16 MB'
    r = bytearray(rom) + b'\xff' * (SIZE - len(rom))
    rep = []
    # 1) habilidades
    for ref in ABIL_REFS: assert u32(r, ref) == GBA + ABIL_OLD, hex(ref)
    blk = rom[ABIL_OLD:ABIL_OLD + ABIL_N * ABIL_REC]
    r[ABIL_NEW:ABIL_NEW + ABIL_CAP * ABIL_REC] = blk + bytes(ABIL_REC * (ABIL_CAP - ABIL_N))
    for ref in ABIL_REFS: struct.pack_into('<I', r, ref, GBA + ABIL_NEW)
    rep.append('habilidades: %d registros -> 0x%X (capacidade %d), %d ponteiros' % (ABIL_N, ABIL_NEW, ABIL_CAP, len(ABIL_REFS)))
    # 2) classes
    for ref in JOB_REFS: assert u32(r, ref) == GBA + JOB_OLD, hex(ref)
    blk = rom[JOB_OLD:JOB_OLD + JOB_N * JOB_REC]
    r[JOB_NEW:JOB_NEW + JOB_CAP * JOB_REC] = blk + bytes(JOB_REC * (JOB_CAP - JOB_N))
    for ref in JOB_REFS: struct.pack_into('<I', r, ref, GBA + JOB_NEW)
    rep.append('classes: %d registros -> 0x%X (capacidade %d), %d ponteiros' % (JOB_N, JOB_NEW, JOB_CAP, len(JOB_REFS)))
    # 3) listas por raça
    for i, p, n in race_lists(rom):
        dst = RACE_NEW + i * RACE_CAP * 8
        r[dst:dst + RACE_CAP * 8] = rom[p:p + n * 8] + bytes(8 * (RACE_CAP - n))
        struct.pack_into('<I', r, RACE_PTRS + 4 * i, GBA + dst)
    rep.append('listas por raça: %d listas -> 0x%X (%d registros cada)' % (RACE_N, RACE_NEW, RACE_CAP))
    if poison:
        r[ABIL_OLD:ABIL_OLD + ABIL_N * ABIL_REC] = b'\xee' * (ABIL_N * ABIL_REC)
        r[JOB_OLD:JOB_OLD + JOB_N * JOB_REC] = b'\xee' * (JOB_N * JOB_REC)
        for i, p, n in race_lists(rom): r[p:p + n * 8] = b'\xee' * (n * 8)
        rep.append('ENVENENADA: tabelas antigas sobrescritas com 0xEE')
    return bytes(r), rep


def validate(old16, new32):
    """Confere: tamanho, cópias idênticas, nenhum ponteiro para as tabelas antigas, ponteiros novos corretos."""
    errs = []
    if len(new32) != SIZE: errs.append('tamanho')
    if new32[ABIL_NEW:ABIL_NEW + ABIL_N * ABIL_REC] != old16[ABIL_OLD:ABIL_OLD + ABIL_N * ABIL_REC]: errs.append('cópia habilidades')
    if new32[JOB_NEW:JOB_NEW + JOB_N * JOB_REC] != old16[JOB_OLD:JOB_OLD + JOB_N * JOB_REC]: errs.append('cópia classes')
    for i, p, n in race_lists(old16):
        q = u32(new32, RACE_PTRS + 4 * i) - GBA
        if new32[q:q + n * 8] != old16[p:p + n * 8]: errs.append('cópia lista %d' % i)
    olds = {GBA + ABIL_OLD, GBA + JOB_OLD} | {u32(old16, RACE_PTRS + 4 * i) for i in range(RACE_N)}
    left = [hex(a) for a in range(0, 0x1000000, 4) if u32(new32, a) in olds]
    if left: errs.append('ponteiros antigos restantes: %s' % left[:10])
    for ref in ABIL_REFS:
        if u32(new32, ref) != GBA + ABIL_NEW: errs.append('ref habilidade %X' % ref)
    for ref in JOB_REFS:
        if u32(new32, ref) != GBA + JOB_NEW: errs.append('ref classe %X' % ref)
    return errs


if __name__ == '__main__':
    src = open(sys.argv[1], 'rb').read()
    out, rep = expand(src, poison='--envenenar' in sys.argv)
    for l in rep: print(l)
    errs = validate(src, out)
    print('validação:', 'ok' if not errs else errs)
    open(sys.argv[2], 'wb').write(out)
