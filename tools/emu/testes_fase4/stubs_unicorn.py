# -*- coding: utf-8 -*-
"""Teste diferencial dos 25 stubs das posições virtuais (tools/asm_hooks.py) no unicorn.
Para cada ponto e várias posições (físicas e virtuais), roda o BL -> veneer -> despachante -> stub na ROM v5 e as 2 instruções
originais na ROM limpa com a posição já trocada pela física, e compara r0-r12, sp e o ponto de volta.
Uso: python3 tools/emu/testes_fase4/stubs_unicorn.py ROM_V5.gba ROM_LIMPA.gba"""
import sys, random, re
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import asm_hooks as H
from unicorn import *
from unicorn.arm_const import *
new = open(sys.argv[1], 'rb').read(); old = open(sys.argv[2], 'rb').read()
ram = bytes(random.Random(1).randrange(256) for _ in range(0x40000))
def mk(rom):
    mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    mu.mem_map(0x08000000, 0x2000000); mu.mem_write(0x08000000, rom)
    mu.mem_map(0x02000000, 0x40000); mu.mem_write(0x02000000, ram); mu.mem_map(0x03000000, 0x8000)
    return mu
A, B = mk(new), mk(old)
phys = lambda p: p if p < H.VPOS0 else (H.VPHYS[p - H.VPOS0] if p - H.VPOS0 < len(H.VPHYS) else 0)
regid = lambda n: {'r%d' % i: UC_ARM_REG_R0 + i for i in range(13)}[n]
bad = 0; rnd = random.Random(7)
for site in H.VSITES:
    a, w, preg = site[:3]; filt = len(site) > 3
    for p in (1, 50, 103, 141, 143, 144, 145, 146, 147, 150):
        init = [0x02000100 + rnd.randrange(0x200) for _ in range(13)]
        init[int(preg[1:])] = p
        for mu, pv in ((A, p), (B, phys(p))):
            for i in range(13): mu.reg_write(UC_ARM_REG_R0 + i, init[i] if i != int(preg[1:]) else pv)
            mu.reg_write(UC_ARM_REG_SP, 0x03007F00); mu.reg_write(UC_ARM_REG_LR, 0x0BADBAD1)
        A.emu_start(a | 1, a + 4, count=2000)          # BL -> veneer -> despachante -> stub -> volta para a + 4
        B.emu_start(a | 1, a + 4, count=10)            # instruções originais com a posição já física
        ra = [A.reg_read(UC_ARM_REG_R0 + i) for i in range(13)]; rb = [B.reg_read(UC_ARM_REG_R0 + i) for i in range(13)]
        rb[int(preg[1:])] = p                          # a posição em si não muda
        if filt and phys(p) in H.FILTER:
            dst = int(re.match(r'ldrb r(\d)', w.split('; ')[1]).group(1)); rb[dst] = 0
        ok = ra == rb and A.reg_read(UC_ARM_REG_SP) == 0x03007F00 and A.reg_read(UC_ARM_REG_PC) == a + 4
        if not ok:
            bad += 1; print('FALHA %X p=%d' % (a, p), [hex(x) for x in ra], [hex(x) for x in rb])
print('stubs testados:', len(H.VSITES), 'falhas:', bad)
