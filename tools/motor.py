# -*- coding: utf-8 -*-
"""Fase 4.2: mecânicas de motor (ASM) do plano, uma por entrada, independentes e reversíveis.
Cada mecânica lista (endereço na ROM, bytes originais, bytes novos); apply() confere os originais antes de gravar.
Os ganchos maiores (com código novo) ficam em tools/asm_hooks.py; aqui ficam as trocas de poucas instruções.

  A1  duração de status por tabela. Cada status com duração tem um bloco na rotina que aplica status (0x08135D60..0x08137390)
      que liga o bit e grava o contador (unidade + 0xD8 + (status - 0x13), 15 contadores) com "movs r1,#N" logo antes do BL
      do setter. DURACAO diz quantos turnos cada status dura; os locais saíram da desmontagem e o Encanto (status 0x1D) foi
      confirmado no mGBA: o Cupido, posto numa habilidade de teste, chamou 0x08135A4C com r1 = 0x1D, a partir de 0x081371EC.
      Status 0x15, 0x16 e 0x21 calculam a duração (não são constantes) e ficam de fora.
  A6  multiplicador do Combo: (10 + 4*JP)/10 -> (10 + 2*JP)/10
      0x08134122 lsls r0,r0,#2 -> lsls r0,r0,#1 (o JP do executor vem de 0x080CB7FC(unidade, 0x26))"""
# status -> endereços da instrução "movs r1,#N" de cada bloco que grava a duração (valor original N)
DUR_SITES = {0x14: [(0x136318, 3)], 0x17: [(0x135DA2, 2), (0x135F80, 2), (0x137322, 1)], 0x18: [(0x137282, 3)],
             0x19: [(0x137256, 3)], 0x1A: [(0x1365A4, 3)], 0x1B: [(0x1368FC, 3)], 0x1C: [(0x1362C0, 3)], 0x1D: [(0x137204, 3)],
             0x1E: [(0x135E6E, 3), (0x137376, 3)], 0x1F: [(0x135E1A, 3), (0x13738E, 3)], 0x20: [(0x1370A0, 3)]}
STATUS_NOME = {0x1D: 'Encanto'}
DURACAO = {0x1D: 2}                 # Encanto: 3 -> 2 turnos (pedido do jogador)

MECANICAS = {
    'A1': dict(nome='Duração de status por tabela: ' + ', '.join('%s %d turnos' % (STATUS_NOME.get(k, 'status 0x%X' % k), v) for k, v in DURACAO.items()),
               patches=[(a, bytes([n, 0x21]), bytes([DURACAO[st], 0x21])) for st in DURACAO for a, n in DUR_SITES[st]]),
    'A6': dict(nome='Combo: (10 + 2xJP)/10', patches=[(0x134122, bytes.fromhex('8000'), bytes.fromhex('4000'))]),
}
ATIVAS = ['A1', 'A6']


def apply(r, rows, ativas=ATIVAS):
    for k in ativas:
        m = MECANICAS[k]
        for a, old, new in m['patches']:
            assert bytes(r[a:a + len(old)]) == old, ('%s: bytes inesperados em %X' % (k, a), bytes(r[a:a + len(old)]).hex())
            r[a:a + len(new)] = new
            rows.append(dict(modulo='motor', alvo='código %X' % a, campo=k, antes=old.hex(' '), depois=new.hex(' '), nota=m['nome']))
