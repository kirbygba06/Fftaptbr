# -*- coding: utf-8 -*-
"""Pipeline da Fase 0: ROM limpa (EU AFXP, 16 MB) -> tradução + rebalance v1 + v2 -> expansão para 32 MB com tabelas movidas -> BPS.
Uso: python3 tools/make_bps.py ROM_LIMPA.gba [--envenenar]
Saída: expansao/FFTA_ptBR_v2_32MB.bps (e expansao/verificacao.json). --envenenar gera também a ROM de teste com as tabelas antigas
sobrescritas (expansao/_teste_envenenada.gba, fora do git), para a bateria do emulador."""
import os, sys, json, zlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import ips, bps, expand32

OUT = os.path.join(ROOT, 'expansao')


def main(clean_path, poison=False):
    os.makedirs(OUT, exist_ok=True)
    clean = open(clean_path, 'rb').read()
    assert len(clean) == 0x1000000, 'ROM de origem precisa ter 16 MB'
    # 1) tradução + v1 + v2 (gerador do rebalance já monta o IPS único de 16 MB)
    subprocess.run([sys.executable, os.path.join(ROOT, 'balance', 'make_v2_ips.py'), clean_path], check=True, cwd=os.path.join(ROOT, 'balance'),
                   stdout=subprocess.DEVNULL)
    r16 = bytearray(clean)
    for o, d in ips.parse(os.path.join(ROOT, 'balance', 'final_v2', 'FFTA_ptBR_rebalance_v2.ips')): r16[o:o + len(d)] = d
    r16 = bytes(r16)
    # 2) expansão + tabelas movidas
    r32, rep = expand32.expand(r16)
    errs = expand32.validate(r16, r32)
    assert not errs, errs
    # 3) BPS (conferido aplicando de volta)
    patch = bps.create(clean, r32)
    assert bps.apply(clean, patch) == r32
    path = os.path.join(OUT, 'FFTA_ptBR_v2_32MB.bps'); open(path, 'wb').write(patch)
    info = dict(origem=dict(tamanho=len(clean), crc32='%08X' % (zlib.crc32(clean) & 0xFFFFFFFF)),
                resultado=dict(tamanho=len(r32), crc32='%08X' % (zlib.crc32(r32) & 0xFFFFFFFF)),
                bps=dict(arquivo=os.path.basename(path), tamanho=len(patch)), relocacao=rep, validacao='ok')
    if poison:
        rp, _ = expand32.expand(r16, poison=True)
        open(os.path.join(OUT, '_teste_envenenada.gba'), 'wb').write(rp)
        info['rom_envenenada'] = '_teste_envenenada.gba (não versionada)'
    json.dump(info, open(os.path.join(OUT, 'verificacao.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1], '--envenenar' in sys.argv)
