# -*- coding: utf-8 -*-
"""Formato BPS (beat): criar e aplicar patches de qualquer tamanho, com CRC32 da origem, do resultado e do próprio patch.
Uso: python3 tools/bps.py criar ORIGEM.gba RESULTADO.gba SAIDA.bps
     python3 tools/bps.py aplicar ORIGEM.gba PATCH.bps SAIDA.gba"""
import sys, zlib, struct

SOURCE_READ, TARGET_READ, SOURCE_COPY, TARGET_COPY = 0, 1, 2, 3


def _num(n):
    out = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n == 0:
            out.append(0x80 | x); return out
        out.append(x); n -= 1


def _signed(n):
    return _num((abs(n) << 1) | (1 if n < 0 else 0))


def create(source, target, metadata=b''):
    """Codificador linear: trechos iguais à origem na mesma posição -> SourceRead; repetições de um byte (>= 16) ->
    TargetCopy do byte anterior (RLE); o resto -> TargetRead. Bom para ROM hacks: o grosso é igual à origem ou é 0xFF."""
    out = bytearray(b'BPS1') + _num(len(source)) + _num(len(target)) + _num(len(metadata)) + metadata
    n, i, tro = len(target), 0, 0          # tro = targetRelativeOffset
    lit = bytearray(); lit_start = 0

    def flush_lit():
        nonlocal lit
        if lit:
            out.extend(_num(((len(lit) - 1) << 2) | TARGET_READ)); out.extend(lit); lit = bytearray()

    while i < n:
        # 1) igual à origem na mesma posição
        if i < len(source) and target[i] == source[i]:
            j = i
            while j < n and j < len(source) and target[j] == source[j]: j += 1
            if j - i >= 4 or j == n:
                flush_lit(); out.extend(_num(((j - i - 1) << 2) | SOURCE_READ)); i = j; continue
        # 2) repetição de um byte (copia do byte anterior já escrito)
        if i > 0 and target[i] == target[i - 1]:
            j = i
            while j < n and target[j] == target[i - 1] and not (j < len(source) and target[j] == source[j] and
                                                                 source[j:j + 8] == target[j:j + 8]):
                j += 1
            if j - i >= 16:
                flush_lit()
                src = i - 1
                out.extend(_num(((j - i - 1) << 2) | TARGET_COPY)); out.extend(_signed(src - tro))
                tro = src + (j - i); i = j; continue
        lit.append(target[i]); i += 1
        if len(lit) >= 1 << 20: flush_lit()
    flush_lit()
    out += struct.pack('<I', zlib.crc32(source) & 0xFFFFFFFF) + struct.pack('<I', zlib.crc32(target) & 0xFFFFFFFF)
    out += struct.pack('<I', zlib.crc32(bytes(out)) & 0xFFFFFFFF)
    return bytes(out)


def apply(source, patch):
    assert patch[:4] == b'BPS1', 'não é BPS'
    p = 4

    def rd():
        nonlocal p
        data, shift = 0, 1
        while True:
            x = patch[p]; p += 1
            data += (x & 0x7F) * shift
            if x & 0x80: return data
            shift <<= 7; data += shift
    ssize, tsize, msize = rd(), rd(), rd(); p += msize
    assert len(source) == ssize, 'tamanho da ROM de origem não confere (%d != %d)' % (len(source), ssize)
    s_crc, t_crc, p_crc = struct.unpack('<III', patch[-12:])
    assert zlib.crc32(source) & 0xFFFFFFFF == s_crc, 'CRC da ROM de origem não confere: ROM errada'
    assert zlib.crc32(patch[:-4]) & 0xFFFFFFFF == p_crc, 'patch corrompido'
    t = bytearray(tsize); o = sro = tro = 0
    end = len(patch) - 12
    while p < end:
        d = rd(); cmd, ln = d & 3, (d >> 2) + 1
        if cmd == SOURCE_READ: t[o:o + ln] = source[o:o + ln]; o += ln
        elif cmd == TARGET_READ: t[o:o + ln] = patch[p:p + ln]; p += ln; o += ln
        else:
            x = rd(); off = (-1 if x & 1 else 1) * (x >> 1)
            if cmd == SOURCE_COPY:
                sro += off; t[o:o + ln] = source[sro:sro + ln]; sro += ln; o += ln
            else:
                tro += off
                for _ in range(ln): t[o] = t[tro]; o += 1; tro += 1
    assert zlib.crc32(t) & 0xFFFFFFFF == t_crc, 'CRC do resultado não confere'
    return bytes(t)


if __name__ == '__main__':
    if sys.argv[1] == 'criar':
        s, t = open(sys.argv[2], 'rb').read(), open(sys.argv[3], 'rb').read()
        b = create(s, t); open(sys.argv[4], 'wb').write(b)
        assert apply(s, b) == t
        print('BPS: %d bytes (origem %d, resultado %d) — conferido' % (len(b), len(s), len(t)))
    elif sys.argv[1] == 'aplicar':
        s, b = open(sys.argv[2], 'rb').read(), open(sys.argv[3], 'rb').read()
        open(sys.argv[4], 'wb').write(apply(s, b)); print('ok')
