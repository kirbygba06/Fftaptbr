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
# início de batalha: o gancho em 0x081291FA zera a tabela e repete lsls/lsrs r0,#16
mu.reg_write(R(0), 0x12345); mu.reg_write(UC_ARM_REG_SP, SP)
mu.emu_start(0x081291FA | 1, 0x081291FE, count=5000)
chk(all(x == 0 for x in table()) and mu.reg_read(R(0)) == 0x2345 and mu.reg_read(UC_ARM_REG_SP) == SP, 'início de batalha: zera a tabela e repete as instruções')
mu.mem_write(U + 0xE8, bytes([0])); chk(check(U, 0x080A838B) == 0, 'batalha nova: dispara de novo')
print('A3:', 'ok' if ok else 'FALHAS')
