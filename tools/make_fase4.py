# -*- coding: utf-8 -*-
"""Pipeline da Fase 4: ROM europeia limpa (CRC32 BA5DE047) -> IPS antigo do slot italiano (reference/, dá a base BB37C277 do
projeto) -> tradução (com textos da v2 e da Fase 3) + v1 + v2 -> 32 MB (Fase 0) -> Fase 2 -> Fase 3 -> BPS.
Uso: python3 tools/make_fase4.py ROM_LIMPA.gba [--rom SAIDA.gba]   (aceita também a base BB37C277; o BPS sai contra a ROM dada)
Saída: expansao/FFTA_ptBR_v5_32MB.bps, expansao/fase4/mudancas.csv, expansao/fase4/verificacao.json, tools/f4_text.py"""
import os, sys, json, zlib, csv, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import ips, bps, expand32, fase2, fase4

OUT = os.path.join(ROOT, 'expansao'); OUT3 = os.path.join(OUT, 'fase4')


def write_f3_text():
    names, cdesc = fase4.f4_text()
    with open(os.path.join(HERE, 'f4_text.py'), 'w', encoding='utf-8') as f:
        f.write('# -*- coding: utf-8 -*-\n"""Gerado por tools/make_fase4.py a partir de balance/fase4_design.py: nomes das classes novas (tabela de nomes)\n'
                'e descrições de classe (banco 0x540368, índice = nome - 1). Usado pela tradução com FFTA_F4=1."""\n')
        f.write('NAMES = %r\nCDESC = %r\n' % (names, cdesc))


def build_r16(clean_path):
    clean = open(clean_path, 'rb').read()
    assert len(clean) == 0x1000000, 'ROM de origem precisa ter 16 MB'
    # módulos v1/v2 (e tools/v2_text.py) atualizados; o IPS único de 16 MB continua sem os textos da Fase 3
    subprocess.run([sys.executable, os.path.join(ROOT, 'balance', 'make_v2_ips.py'), clean_path], check=True,
                   cwd=os.path.join(ROOT, 'balance'), stdout=subprocess.DEVNULL)
    tmp = tempfile.NamedTemporaryFile(suffix='.ips', delete=False).name
    env = dict(os.environ, FFTA_V2='1', FFTA_F4='1')
    subprocess.run([sys.executable, os.path.join(HERE, 'build_patch.py'), clean_path, tmp], check=True, env=env, stdout=subprocess.DEVNULL)
    r = bytearray(clean)
    layers = [tmp] + [os.path.join(ROOT, 'balance', 'final_v1', n + '.ips') for n in ('bal20_classes', 'bal21_itens', 'bal22_habilidades', 'bal23_magias')] + \
             [os.path.join(ROOT, 'balance', 'final_v2', n + '.ips') for n in ('bal24_habilidades_novas', 'bal25_contrajogo')]
    for p in layers:
        for o, d in ips.parse(p): r[o:o + len(d)] = d
    os.remove(tmp)
    return clean, bytes(r)


CLEAN_CRC, BASE_CRC = 0xBA5DE047, 0xBB37C277
ITA_IPS = os.path.join(ROOT, 'reference', 'FFTA_ptBR_v2_menus_status_slot_italiano.ips')


def project_base(path):
    """A base do projeto (BB37C277) é a ROM europeia limpa com o IPS antigo de menus/status no slot italiano.
    Devolve (bytes da ROM dada, caminho de um arquivo com a base)."""
    given = open(path, 'rb').read(); crc = zlib.crc32(given) & 0xFFFFFFFF
    if crc == BASE_CRC: return given, path
    assert crc == CLEAN_CRC, 'ROM com CRC32 %08X: use a europeia limpa (BA5DE047)' % crc
    b = bytearray(given)
    for o, d in ips.parse(ITA_IPS): b[o:o + len(d)] = d
    assert zlib.crc32(b) & 0xFFFFFFFF == BASE_CRC
    tmp = tempfile.NamedTemporaryFile(suffix='.gba', delete=False); tmp.write(b); tmp.close()
    return given, tmp.name


def main(argv):
    given, clean_path = project_base(argv[0])
    rom_out = next((argv[i + 1] for i, a in enumerate(argv) if a == '--rom'), None)
    opt = False
    os.makedirs(OUT3, exist_ok=True)
    write_f3_text()
    clean, r16 = build_r16(clean_path)
    r32, rep = expand32.expand(r16)
    assert not expand32.validate(r16, r32)
    r4, rows = fase2.apply(r32, fase2.MODULES, extra=fase4.build)
    errs = fase2.validate(r32, r4, fase4.MENU_CHANGED)
    if any(u32 == fase4.GBA + fase4.F3.SET_OLD for u32 in (int.from_bytes(r4[a:a + 4], 'little') for a in range(0, 0x1000000, 4))):
        errs.append('ponteiro antigo da tabela de conjuntos')
    assert not errs, errs
    clean = given                                          # o BPS aplica direto na ROM que o usuário tem
    patch = bps.create(clean, r4); assert bps.apply(clean, patch) == r4
    name = 'FFTA_ptBR_v5_32MB_com_erudito.bps' if opt else 'FFTA_ptBR_v5_32MB.bps'
    open(os.path.join(OUT, name), 'wb').write(patch)
    if rom_out: open(rom_out, 'wb').write(r4)
    sfx = '_com_erudito' if opt else ''
    with open(os.path.join(OUT3, 'mudancas%s.csv' % sfx), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, ['modulo', 'alvo', 'campo', 'antes', 'depois', 'nota', 'registro'], extrasaction='ignore'); w.writeheader()
        [w.writerow(x) for x in rows]
    info = dict(origem=dict(tamanho=len(clean), crc32='%08X' % (zlib.crc32(clean) & 0xFFFFFFFF)),
                resultado=dict(tamanho=len(r4), crc32='%08X' % (zlib.crc32(r4) & 0xFFFFFFFF)),
                bps=dict(arquivo=name, tamanho=len(patch)), fase0=rep, mudancas=len(rows), validacao='ok')
    json.dump(info, open(os.path.join(OUT3, 'verificacao%s.json' % sfx), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
