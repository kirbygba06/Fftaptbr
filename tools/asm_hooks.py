# -*- coding: utf-8 -*-
"""Fase 4 (plano A): ganchos em código para classes com ID próprio (índice >= 116 na tabela de classes movida).
Montado com keystone (Thumb). Endereços da ROM EU AFXP; JOB = tabela de classes movida (índice i em JOB + 0x34*i).

O que o jogo fazia (desmontagem + GDB no mGBA, ver expansao/fase4/README.md):
  0x080CC37C  monta a lista do Mudar Classe: índices 43 -> 2 da raça, com requisito (AP da posição >= AP exigido) ou flag global
  0x080CC9D0  conjunto da unidade (+0x36) -> classe, só nas faixas fixas por raça (2-12, 13-19, 20-27, 28-35, 36-43)
  0x080CCE28  posição da lista da raça -> classe: laço 0..0x73
  0x080CC8BC  lista de conjuntos secundários pelas posições com AP da unidade, até o byte +0x34 (tamanho da lista da raça,
              gravado quando a unidade entra no clã e nunca recalculado)
Ganchos:
  H1  desvio na entrada de 0x080CC37C: roda a função original e acrescenta as classes novas da raça cujo requisito a unidade cumpre,
      com o bit 0x80 ligado (na lista, 0x80 = "pode escolher"; sem ele a classe aparece mas o x é recusado no estado 4 da tela,
      0x08088AD8, que lê o byte +0x1288 da entrada)
  H2  em 0x080CCA58 (não achou na faixa da raça): procura o conjunto nas classes novas
  P1  0x080CCE82 cmp r6,#0x73 -> #0x7F (posição -> classe enxerga os índices novos)
  P2  0x080CC8C4 e 0x080CC92E ldrb r0,[r0] -> movs r0,#VPOS_END (percorre também as posições virtuais)
  P3  0x080D0AA6 e 0x080D0B20 (listas de reação e suporte, função 0x080D0A0C): mesmo limite +0x34 -> #VPOS_END
  AP  posições virtuais: o vetor de AP da unidade tem 144 bytes (+0x40..+0xCF, posições 0-143); +0xD0 em diante são campos de
      batalha e contadores. A lista humana ocupa 1-141, então as posições 144+ da lista (só o Humano usa) são virtuais: cada
      ponto do código que monta o endereço unidade+0x40+posição (25 lugares, VSITES) passa por um stub que troca a posição
      virtual por uma física que nenhuma classe de clã usa (VPHYS: 0 = buraco de todas as listas; 103 e 104 = entradas
      inativas do Mago Azul; 141 = classe 77, "Oficial", só de NPC). A posição virtual continua valendo para a lista da raça
      (custo de AP, habilidade) e para os pares de ensino dos itens.
As classes novas não usam as flags globais de "classe liberada" (índice + 3): a faixa de flags acima de 46 é usada pelo jogo."""
import struct
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

GBA = 0x08000000
CODE = 0x1070000            # área do código novo (ROM de 32 MB)
NEWTAB = 0x106F000          # lista de índices das classes novas (bytes, termina em 0)
VENEER = 0x370D68          # 256 bytes de 0xFF sem referência, ao alcance do BL (+-4 MB) dos pontos de acesso
VPOS0 = 144                 # primeira posição virtual
VPHYS = [0, 103, 104, 141]  # posição física de cada posição virtual (144, 145, ...)
VPOS_END = VPOS0 + len(VPHYS)
FILTER = (103, 104, 141)    # físicas emprestadas que caem na faixa de alguma classe: o teste "tem AP na faixa" (0x080801E8) as ignora
# pontos do código que montam unidade+0x40+posição. (endereço da janela de 4 bytes trocada por BL, instruções originais,
# registrador da posição). Fora da lista: 0x080CDC86 e 0x080D1096 (posição vinda de dados fixos, sempre < 144).
VSITES = [
    (0x0804AF20, 'adds r0, #0x40; adds r7, r0, r6', 'r6'),
    (0x0806439E, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x0807E230, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x0807E252, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x0807EC30, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x0807ED6A, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x080801E8, 'adds r0, r1, r2; ldrb r0, [r0]', 'r2', 'filter'),
    (0x080AB37E, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x080AB39C, 'adds r0, #0x40; adds r0, r0, r6', 'r6'),
    (0x080CC4C6, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x080CC8D0, 'adds r0, #0x40; adds r0, r0, r4', 'r4'),
    (0x080CE90E, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x080CEA34, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x080CEB92, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x080D09D4, 'adds r0, #0x40; adds r0, r0, r1', 'r1'),
    (0x080D0AC8, 'adds r0, #0x40; adds r0, r0, r1', 'r1'),
    (0x080D0BF4, 'adds r0, #0x40; adds r0, r0, r2', 'r2'),
    (0x080D0D78, 'adds r0, #0x40; adds r0, r0, r3', 'r3'),
    (0x080D0FA2, 'adds r0, #0x40; adds r0, r0, r1', 'r1'),
    (0x080D0FBE, 'adds r0, #0x40; adds r0, r0, r1', 'r1'),
    (0x0812CD44, 'adds r0, r3, r2; ldrb r1, [r0]', 'r2'),
    (0x0812CDB6, 'adds r0, r1, r5; ldrb r0, [r0]', 'r5'),
    (0x08136ADC, 'adds r0, #0x40; adds r0, r0, r5', 'r5'),
    (0x08136C72, 'adds r1, #0x40; adds r1, r1, r0', 'r0'),
    (0x081379AA, 'adds r0, #0x40; add r0, r8', 'r8'),
]


def asm(src, addr):
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    enc, _ = ks.asm(src, addr)
    out = bytes(enc)
    # o ARM7TDMI só executa Thumb-1: rejeita qualquer instrução de 32 bits que não seja BL (o keystone gera Thumb-2 sem avisar).
    # O trecho de código é medido montando a fonte com 'ldr rX, =valor' trocado por 'ldr rX, [pc, #0]' (mesmo tamanho, sem pool).
    import re
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
    code_len = len(bytes(ks.asm(re.sub(r'ldr (r\d), =\S+', r'ldr \1, [pc, #0]', src), addr)[0]))
    for i in Cs(CS_ARCH_ARM, CS_MODE_THUMB).disasm(out[:code_len], addr):
        if i.size == 4 and i.mnemonic != 'bl':
            raise AssertionError('instrução Thumb-2 em %08x: %s %s' % (i.address, i.mnemonic, i.op_str))
        # BL do Thumb-1 alcança só +-4 MB; fora disso o keystone gera o BL do Thumb-2 (bits J1/J2), que o ARM7TDMI lê errado
        if i.mnemonic == 'bl' and (i.bytes[3] & 0xF8) != 0xF8:
            raise AssertionError('BL fora do alcance do Thumb-1 em %08x: %s' % (i.address, i.op_str))
    return out


def trampoline(addr, target, reg):
    """8 bytes em addr: ldr reg,[pc,#0]; bx reg; .word target|1 (addr deve ter (addr+4) alinhado a 4)."""
    assert (addr + 4) % 4 == 0, hex(addr)
    ldr = 0x4800 | (reg << 8)                 # ldr rX, [pc, #0]
    bx = 0x4700 | (reg << 3)
    return struct.pack('<HHI', ldr, bx, GBA + target | 1)


def build(job_base, req_base, race_ptrs, new_indices, custom=()):
    """custom: [(endereço GBA da janela de 4 bytes, bytes originais, fonte do stub)] que também passam pelo veneer/despachante."""
    """Devolve {endereço: bytes} com os patches e o código novo."""
    J, Q, RP = GBA + job_base, GBA + req_base, GBA + race_ptrs
    T = GBA + NEWTAB
    src = f"""
h1_wrap:
    push {{r4, r5, r6, r7, lr}}
    mov r4, r0
    mov r5, r1
    bl h1_orig
    lsls r0, r0, #24
    lsrs r0, r0, #24
    mov r6, r0
    ldr r7, =0x{T:08x}
h1_loop:
    ldrb r0, [r7]
    cmp r0, #0
    beq h1_done
    ldr r1, =0x{J:08x}
    movs r2, #0x34
    muls r2, r0, r2
    adds r1, r1, r2
    ldrb r2, [r1, #4]
    ldrb r3, [r4, #6]
    cmp r2, r3
    bne h1_next
    push {{r0}}
    mov r0, r4
    bl req_ok
    mov r3, r0
    pop {{r0}}
    cmp r3, #0
    beq h1_next
    movs r3, #0x80
    orrs r3, r0
    strb r3, [r5, r6]
    adds r6, #1
h1_next:
    adds r7, #1
    b h1_loop
h1_done:
    mov r0, r6
    pop {{r4, r5, r6, r7}}
    pop {{r1}}
    bx r1
h1_orig:
    push {{r4, r5, r6, r7, lr}}
    mov r7, sl
    mov r6, sb
    mov r5, r8
    ldr r3, =0x080CC385
    bx r3

req_ok:
    push {{r4, r5, r6, r7, lr}}
    mov r4, r0
    mov r2, r1
    adds r2, #0x30
    ldrb r2, [r2]
    cmp r2, #0
    beq rq_yes
    ldr r5, =0x{Q:08x}
    lsls r2, r2, #2
    adds r5, r5, r2
    movs r6, #0
rq_loop:
    ldrb r0, [r5]
    cmp r0, #0
    beq rq_yes
    ldrb r7, [r5, #1]
    mov r1, r0
    mov r0, r4
    bl count_learned
    cmp r0, r7
    blt rq_no
    adds r5, #2
    adds r6, #1
    cmp r6, #2
    blt rq_loop
rq_yes:
    movs r0, #1
    b rq_ret
rq_no:
    movs r0, #0
rq_ret:
    pop {{r4, r5, r6, r7}}
    pop {{r1}}
    bx r1

count_learned:
    push {{r4, r5, r6, r7, lr}}
    mov r4, r0
    ldr r2, =0x{J:08x}
    movs r3, #0x34
    muls r3, r1, r3
    adds r2, r2, r3
    adds r2, #0x2e
    ldrb r5, [r2]
    ldrb r6, [r2, #1]
    ldrb r3, [r4, #6]
    lsls r3, r3, #2
    ldr r2, =0x{RP:08x}
    ldr r7, [r2, r3]
    movs r0, #0
cl_loop:
    cmp r5, r6
    bgt cl_done
    lsls r2, r5, #3
    adds r2, r7, r2
    ldrb r3, [r2, #6]
    cmp r3, #1
    bne cl_next
    ldrb r3, [r2, #7]
    mov r1, r5
    cmp r1, #{VPOS0}
    blo cl_phys
{ladder('r1', 'cl_phys', 'cl')}
cl_phys:
    adds r1, r4, r1
    adds r1, #0x40
    ldrb r1, [r1]
    lsls r1, r1, #25
    lsrs r1, r1, #25
    cmp r1, r3
    blo cl_next
    adds r0, #1
cl_next:
    adds r5, #1
    b cl_loop
cl_done:
    pop {{r4, r5, r6, r7}}
    pop {{r1}}
    bx r1

H2SPLIT
h2_fb:
    mov r0, r8
    adds r0, #0x36
    ldrb r2, [r0]
    ldr r3, =0x{T:08x}
h2_loop:
    ldrb r0, [r3]
    cmp r0, #0
    beq h2_none
    ldr r1, =0x{J:08x}
    movs r4, #0x34
    muls r4, r0, r4
    adds r4, r4, r1
    ldrb r5, [r4, #0x10]
    cmp r5, r2
    beq h2_found
    adds r3, #1
    b h2_loop
h2_found:
    ldr r1, =0x080CCA83
    bx r1
h2_none:
    mov r0, r8
    movs r1, #3
    ldr r3, =0x080CB7FD
    bl call_r3
    ldr r3, =0x080CCA61
    bx r3
call_r3:
    bx r3
"""
    s1, s2 = src.split('H2SPLIT')
    h1, h2 = CODE, CODE + 0x400            # cada bloco montado no seu endereço, com o seu pool de literais
    c1, c2 = asm(s1, GBA + h1), asm(s2, GBA + h2)
    assert len(c1) < 0x400
    code = c1 + b'\xff' * (0x400 - len(c1)) + c2
    patches = {CODE: code, NEWTAB: bytes(new_indices) + b'\0'}
    patches[0x0CC37C] = trampoline(0x0CC37C, h1, 2)
    patches[0x0CCA58] = trampoline(0x0CCA58, h2, 1)
    patches[0x0CCE82] = asm('cmp r6, #0x7f', GBA + 0x0CCE82)
    patches[0x0CC8C4] = asm('movs r0, #%d' % VPOS_END, GBA + 0x0CC8C4)
    patches[0x0CC92E] = asm('movs r0, #%d' % VPOS_END, GBA + 0x0CC92E)
    patches[0x0D0AA6] = asm('movs r1, #%d' % VPOS_END, GBA + 0x0D0AA6)
    patches[0x0D0B20] = asm('movs r7, #%d' % VPOS_END, GBA + 0x0D0B20)
    # posições virtuais. O BL do Thumb-1 não alcança a área nova (32 MB), então cada ponto faz BL para um veneer único em
    # VENEER, que salta para o despachante D; D acha o stub do ponto pelo endereço de retorno (lr) numa tabela (retorno, stub).
    addr = CODE + len(code); addr = (addr + 0x3F) & ~0x3F; base = addr
    D = addr; table = addr + 0x40
    stubs_at = table + 8 * (len(VSITES) + len(custom)); addr = stubs_at; stubs = b''; pairs = []
    for k, site in enumerate(VSITES):
        a, w, preg = site[:3]
        st = asm(vstub(k, w, preg, len(site) > 3), GBA + addr)
        pairs.append((a + 4 | 1, GBA + addr | 1))
        stubs += st; addr += len(st)
        while addr % 4: stubs += b'\x00'; addr += 1
    for a, orig, src in custom:
        st = asm(src, GBA + addr)
        pairs.append((a + 4 | 1, GBA + addr | 1))
        stubs += st; addr += len(st)
        while addr % 4: stubs += b'\x00'; addr += 1
    dsrc = f'''
    sub sp, #4
    push {{r0, r1, r2}}
    mov r0, lr
    ldr r1, =0x{GBA + table:08x}
d_loop:
    ldr r2, [r1]
    adds r1, #8
    cmp r2, r0
    bne d_loop
    subs r1, #4
    ldr r0, [r1]
    str r0, [sp, #12]
    pop {{r0, r1, r2}}
    pop {{pc}}
'''
    dcode = asm(dsrc, GBA + D); assert len(dcode) <= 0x40
    patches[base] = dcode + b'\0' * (0x40 - len(dcode)) + b''.join(struct.pack('<II', *p) for p in pairs) + stubs
    # veneer: sub sp,#4; push {r0}; ldr r0,[pc,#4]; str r0,[sp,#4]; pop {r0,pc}; (alinhamento); .word D|1
    v = asm('sub sp, #4\npush {r0}\nldr r0, [pc, #4]\nstr r0, [sp, #4]\npop {r0, pc}', GBA + VENEER)
    assert len(v) == 10 and VENEER % 4 == 0
    patches[VENEER] = v + b'\0\0' + struct.pack('<I', GBA + D | 1)
    for site in VSITES:
        patches[site[0] - GBA] = asm('bl #0x%08x' % (GBA + VENEER), site[0])
    for a, orig, src in custom:
        patches[a - GBA] = asm('bl #0x%08x' % (GBA + VENEER), a)
    return patches, dict(h1=h1, h2=h2, code_len=len(code), vcode=(base, len(patches[base])))


def ladder(reg, done, tag):
    """reg (virtual >= VPOS0) -> física; posição virtual fora da tabela vira 0."""
    out = []
    for i, ph in enumerate(VPHYS):
        out.append('%s_v%d:\n    cmp %s, #%d\n    bne %s_v%d\n    movs %s, #%d\n    b %s' % (tag, i, reg, VPOS0 + i, tag, i + 1, reg, ph, done))
    out.append('%s_v%d:\n    movs %s, #0\n    b %s' % (tag, len(VPHYS), reg, done))
    return '\n'.join(out)


def vstub(k, w, preg, filt):
    import re
    used = set(re.findall(r'\br\d\b', w)) | {preg}
    rt = next('r%d' % i for i in range(8) if 'r%d' % i not in used)
    body = re.sub(r'\b%s\b' % preg, rt, w)
    body = re.sub(r'add (r\d), (r\d)$', r'adds \1, \1, \2', body.strip())      # add rD, rT (formato high) -> adds rD, rD, rT
    body = body.replace('; ', '\n    ')
    t = 's%d' % k
    src = f"""
{t}:
    push {{{rt}}}
    mov {rt}, {preg}
    cmp {rt}, #{VPOS0}
    blo {t}_do
{ladder(rt, t + '_do', t)}
{t}_do:
    {body}
"""
    if filt:
        dst = re.match(r'ldrb (r\d)', w.split('; ')[1]).group(1)
        src += ''.join('    cmp %s, #%d\n    beq %s_z\n' % (rt, f, t) for f in FILTER) + f"    b {t}_e\n{t}_z:\n    movs {dst}, #0\n{t}_e:\n"
    src += f"    pop {{{rt}}}\n    bx lr\n"
    return src


def check_vsites(r):
    """Confere os bytes originais de cada janela (montando as instruções originais no próprio endereço)."""
    for site in VSITES:
        a, w = site[:2]
        b = asm(w.replace('; ', '\n'), a)
        assert len(b) == 4 and bytes(r[a - GBA:a - GBA + 4]) == b, ('janela inesperada em %X' % a, b.hex(), bytes(r[a - GBA:a - GBA + 4]).hex())


ORIG = {0x0CC37C: bytes.fromhex('f0b55746 4e464546'), 0x0CCA58: bytes.fromhex('40460321 fef7cefe'),
        0x0CCE82: bytes.fromhex('732e'), 0x0CC8C4: bytes.fromhex('0078'), 0x0CC92E: bytes.fromhex('0078'),
        0x0D0AA6: bytes.fromhex('0978'), 0x0D0B20: bytes.fromhex('3f78')}


def check_orig(r):
    """Confere que os bytes originais estão onde o gancho espera (protege contra ROM diferente)."""
    check_vsites(r)
    assert bytes(r[VENEER:VENEER + 0x100]) == b'\xff' * 0x100, 'área do veneer ocupada'

    for a, b in ORIG.items():
        assert bytes(r[a:a + len(b)]) == b, ('bytes inesperados em %X: %s' % (a, bytes(r[a:a + len(b)]).hex()))
