# -*- coding: utf-8 -*-
"""Pipeline da Fase 2: ROM limpa -> tradução + v1 + v2 (IPS de 16 MB) -> expansão para 32 MB (Fase 0) -> Fase 2 -> BPS.
Uso: python3 tools/make_fase2.py ROM_LIMPA.gba [--sem MODULO ...] [--rom SAIDA.gba]
Saída: expansao/FFTA_ptBR_v3_32MB.bps, expansao/fase2/mudancas.csv, expansao/fase2/verificacao.json
--sem desliga um módulo (afinidades, requisitos, habilidades, classes, itens): é a reversão por módulo.
--rom grava também a ROM de 32 MB resultante (para o emulador; não vai para o git)."""
import os, sys, json, zlib, csv, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import ips, bps, expand32, fase2

OUT = os.path.join(ROOT, 'expansao'); OUT2 = os.path.join(OUT, 'fase2')


def build_r32(clean_path):
    clean = open(clean_path, 'rb').read()
    assert len(clean) == 0x1000000, 'ROM de origem precisa ter 16 MB'
    subprocess.run([sys.executable, os.path.join(ROOT, 'balance', 'make_v2_ips.py'), clean_path], check=True, cwd=os.path.join(ROOT, 'balance'),
                   stdout=subprocess.DEVNULL)
    r16 = bytearray(clean)
    for o, d in ips.parse(os.path.join(ROOT, 'balance', 'final_v2', 'FFTA_ptBR_rebalance_v2.ips')): r16[o:o + len(d)] = d
    r32, rep = expand32.expand(bytes(r16))
    assert not expand32.validate(bytes(r16), r32)
    return clean, r32, rep


def main(argv):
    clean_path = argv[0]
    off = [argv[i + 1] for i, a in enumerate(argv) if a == '--sem']
    rom_out = next((argv[i + 1] for i, a in enumerate(argv) if a == '--rom'), None)
    mods = [m for m in fase2.MODULES if m not in off]
    os.makedirs(OUT2, exist_ok=True)
    clean, r32, rep = build_r32(clean_path)
    r3, rows = fase2.apply(r32, mods)
    errs = fase2.validate(r32, r3); assert not errs, errs
    patch = bps.create(clean, r3); assert bps.apply(clean, patch) == r3
    name = 'FFTA_ptBR_v3_32MB.bps' if not off else 'FFTA_ptBR_v3_32MB_sem_%s.bps' % '_'.join(off)
    open(os.path.join(OUT, name), 'wb').write(patch)
    if rom_out: open(rom_out, 'wb').write(r3)
    with open(os.path.join(OUT2, 'mudancas.csv'), 'w', newline='', encoding='utf-8') as f:
        keys = ['modulo', 'alvo', 'campo', 'antes', 'depois', 'nota', 'registro']
        w = csv.DictWriter(f, keys, extrasaction='ignore'); w.writeheader(); [w.writerow(x) for x in rows]
    info = dict(origem=dict(tamanho=len(clean), crc32='%08X' % (zlib.crc32(clean) & 0xFFFFFFFF)),
                resultado=dict(tamanho=len(r3), crc32='%08X' % (zlib.crc32(r3) & 0xFFFFFFFF)),
                bps=dict(arquivo=name, tamanho=len(patch)), modulos=mods, fase0=rep, mudancas=len(rows), validacao='ok')
    json.dump(info, open(os.path.join(OUT2, 'verificacao.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
