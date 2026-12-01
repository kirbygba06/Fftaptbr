# -*- coding: utf-8 -*-
"""Fase 4.2: mecânicas de motor (ASM) do plano, uma por entrada, independentes e reversíveis.
Cada mecânica lista (endereço na ROM, bytes originais, bytes novos); apply() confere os originais antes de gravar.
Os ganchos maiores (com código novo) ficam em tools/asm_hooks.py; aqui ficam as trocas de poucas instruções.

  A1  duração de status por tabela. Cada status com duração tem um bloco na rotina que aplica status (0x08135D60..0x08137390)
      que liga o bit e grava o contador (unidade + 0xD8 + (status - 0x13), 15 contadores) com "movs r1,#N" logo antes do BL
      do setter. DURACAO diz quantos turnos cada status dura; os locais saíram da desmontagem e o Encanto (status 0x1D) foi
      confirmado no mGBA: o Cupido, posto numa habilidade de teste, chamou 0x08135A4C com r1 = 0x1D, a partir de 0x081371EC.
      Status 0x15, 0x16 e 0x21 calculam a duração (não são constantes) e ficam de fora.
  A3  Dragonheart uma vez por batalha. A reação é o caso 12 do despachante 0x08132368, que no fim pergunta 0x080D1320(r6) ("o
      alvo já tem Auto-Vida?") e só dispara se não tiver. O BL em 0x08132606 passa a ir a um stub (via veneer/despachante de
      asm_hooks): se a unidade está na tabela USED (16 ponteiros em EWRAM 0x0203FFC0, área que fica zerada), responde "já tem";
      senão, e só quando a chamada vem da execução do golpe (o retorno de 0x081326CC salvo na pilha, a 0x44 do sp do stub, é
      0x080A838B; a previsão de acerto chama pelo 0x081327A7), anota a unidade. O reset de status de cada unidade no início da
      batalha (0x0809A9B4) tira a unidade da tabela, no gancho em 0x0809AB8C (pop {r4}; pop {r0}).
      Limite: a tabela fica na RAM e não vai para o save; ao retomar uma batalha suspensa, o Dragonheart volta a valer.
      DESLIGADA: 0x0809A9B4 não roda no início da batalha. Ele limpa os status no KO e em cópias de registro (chamado por
      0x0809D2C4, 0x080A18F8 e 0x08136710), então o Dragonheart voltaria a valer a cada morte. 0x080A2F68 e 0x080A18F8 também
      rodam durante os turnos. Falta achar a rotina que monta a batalha (só uma vez) para zerar a tabela ali.
      A lógica passa no teste tools/emu/testes_fase4/a3_unicorn.py.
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
USED = 0x0203FFC0
A3_SITES = [
    (0x08132606, bytes.fromhex('9ef78bfe'), f'''
    push {{r4, lr}}
    mov r4, r0
    ldr r3, =0x080D1321
    bl a3_call
    cmp r0, #0
    bne a3_done
    ldr r1, =0x{USED:08x}
    movs r2, #16
a3_find:
    ldr r3, [r1]
    cmp r3, r4
    beq a3_used
    adds r1, #4
    subs r2, #1
    bne a3_find
    ldr r3, [sp, #0x4c]
    ldr r1, =0x080A838B
    cmp r3, r1
    bne a3_done
    ldr r1, =0x{USED:08x}
    movs r2, #16
a3_ins:
    ldr r3, [r1]
    cmp r3, #0
    beq a3_put
    adds r1, #4
    subs r2, #1
    bne a3_ins
    b a3_done
a3_put:
    str r4, [r1]
    b a3_done
a3_used:
    movs r0, #1
a3_done:
    pop {{r4}}
    pop {{r1}}
    bx r1
a3_call:
    bx r3
'''),
    (0x0809AB8C, bytes.fromhex('10bc01bc'), f'''
    ldr r1, =0x{USED:08x}
    movs r2, #16
    movs r0, #0
a3r_loop:
    ldr r3, [r1]
    cmp r3, r4
    bne a3r_next
    str r0, [r1]
a3r_next:
    adds r1, #4
    subs r2, #1
    bne a3r_loop
    pop {{r4}}
    pop {{r0}}
    bx lr
'''),
]
MECANICAS['A3'] = dict(nome='Dragonheart uma vez por batalha', patches=[], custom=A3_SITES)
ATIVAS = ['A1', 'A6']             # A3 pronta mas desligada: falta um ponto de "início de batalha" para zerar a tabela


def custom_sites(r, ativas=None):
    out = []
    for k in (ativas or ATIVAS):
        for a, orig, src in MECANICAS[k].get('custom', []):
            assert bytes(r[a - 0x08000000:a - 0x08000000 + len(orig)]) == orig, ('%s: bytes inesperados em %X' % (k, a))
            out.append((a, orig, src))
    return out


def apply(r, rows, ativas=ATIVAS):
    for k in ativas:
        m = MECANICAS[k]
        for a, old, new in m['patches']:
            assert bytes(r[a:a + len(old)]) == old, ('%s: bytes inesperados em %X' % (k, a), bytes(r[a:a + len(old)]).hex())
            r[a:a + len(new)] = new
            rows.append(dict(modulo='motor', alvo='código %X' % a, campo=k, antes=old.hex(' '), depois=new.hex(' '), nota=m['nome']))
