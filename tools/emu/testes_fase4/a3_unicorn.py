# -*- coding: utf-8 -*-
"""Teste da A3 (Dragonheart uma vez por batalha) no unicorn, com o código da própria ROM v5.
Uso: python3 tools/emu/testes_fase4/a3_unicorn.py ROM_V5.gba"""
import sys, struct
from unicorn import *
from unicorn.arm_const import *
rom = open(sys.argv[1], 'rb').read()
mu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
mu.mem_map(0x08000000, 0x2000000); mu.mem_write(0x08000000, rom)
mu.mem_map(0x02000000, 0x40000); mu.mem_map(0x03000000, 0x8000)
USED = 0x0203FFC0; U = 0x02000080; SP = 0x03007E00
R = lambda n: UC_ARM_REG_R0 + n


def check(unit, ret_caller):
    mu.mem_write(SP + 0x44, struct.pack('<I', ret_caller))
    for i in range(13): mu.reg_write(R(i), 0x1110 + i)
    mu.reg_write(R(0), unit); mu.reg_write(R(6), unit); mu.reg_write(UC_ARM_REG_SP, SP)
    mu.emu_start(0x08132606 | 1, 0x0813260A, count=5000)
    assert mu.reg_read(UC_ARM_REG_SP) == SP and all(mu.reg_read(R(i)) == 0x1110 + i for i in range(4, 13) if i != 6)
    return mu.reg_read(R(0)) & 0xFF


def table(): return [struct.unpack_from('<I', mu.mem_read(USED, 64), 4 * k)[0] for k in range(16)]


ok = True
def chk(cond, msg):
    global ok
    print(('ok   ' if cond else 'FALHA ') + msg); ok &= cond
chk(check(U, 0x081327A7) == 0 and U not in table(), 'previsão: dispara e não anota')
chk(check(U, 0x080A838B) == 0 and U in table(), 'primeira execução: dispara e anota')
chk(check(U, 0x080A838B) == 1, 'segunda execução: bloqueada')
chk(check(U, 0x081327A7) == 1, 'previsão depois de usada: bloqueada')
chk(check(U + 0x108, 0x080A838B) == 0, 'outra unidade: dispara')
mu.mem_write(U + 0xE8, bytes([0x04])); chk(check(U + 0x210, 0x080A838B) == 0 and (U + 0x210) in table(), 'terceira unidade anotada')
mu.mem_write(U + 0x210 + 0xE8, bytes([0x04])); chk(check(U + 0x318, 0x080A838B) == 0, '(sanidade)')
mu.mem_write(U + 0x318 + 0xE8, bytes([0x04])); chk(check(U + 0x318, 0x080A838B) == 1, 'já com Auto-Vida: não dispara (comportamento original)')
# reset de batalha
mu.mem_write(SP, struct.pack('<II', 0xAAAA, 0x0809AB91 | 0)); mu.reg_write(R(4), U); mu.reg_write(UC_ARM_REG_SP, SP)
mu.emu_start(0x0809AB8C | 1, 0x0809AB90, count=5000)
chk(U not in table() and mu.reg_read(R(4)) == 0xAAAA and mu.reg_read(UC_ARM_REG_SP) == SP + 8, 'reset: tira a unidade e repete pop {r4}; pop {r0}')
mu.mem_write(U + 0xE8, bytes([0])); chk(check(U, 0x080A838B) == 0, 'depois do reset: dispara de novo')
print('A3:', 'ok' if ok else 'FALHAS')
