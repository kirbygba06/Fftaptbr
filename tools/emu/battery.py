# -*- coding: utf-8 -*-
"""Bateria de regressão: roda os mesmos roteiros em duas ROMs e compara as capturas.
  menus  : estado 3 (mapa-múndi) -> Grupo -> Marche -> status, Mudar Classe (2 classes), Habilidades/Info (telas estáticas: comparação exata)
  batalha: estado 2 (turno do Montblanc) -> Ação -> Magia Negra -> Gelo -> alvo -> confirma (sequência: comparação por quadro mais parecido)
Uso: python3 tools/emu/battery.py ROM_BASE.gba ROM_TESTE.gba [saida_dir]
Os estados game.ss2/game.ss3 ficam em EMU_WORK (feitos a partir do save do jogador; não vão para o repositório)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image, ImageChops

MENUS = [('F3 w2.5', 'mapa'), ('Return w1.5', 'menu'), ('x w2', 'grupo'), ('x w1.5', 'status'), ('Down Down x w2', 'mudar-classe'),
         ('Right w0.8', 'classe-2'), ('Right w0.8', 'classe-3'), ('z w1.2', 'volta'), ('Up x w1.5', 'conjuntos'), ('x w1.5', 'secundario'),
         ('s w1.5', 'info')]
BATALHA = 'F2 w2 Down x Down x Down Down x Right Right Right x x w0.6 x'


def run(rom):
    out = {}
    emu.start(rom)
    for seq, tag in MENUS:
        emu.press(seq); out[tag] = emu.shot()
    emu.press('F2 w2.5'); emu.press(BATALHA.replace('F2 w2 ', ''), gap=0.6)
    out['batalha'] = emu.burst(34)
    emu.stop()
    return out


def diff(a, b):
    A, B = Image.open(a).convert('RGB'), Image.open(b).convert('RGB')
    bbox = ImageChops.difference(A, B).getbbox()
    if not bbox: return 0
    d = ImageChops.difference(A, B).convert('L').point(lambda v: 255 if v > 24 else 0)
    return sum(1 for p in d.get_flattened_data() if p) if hasattr(d, 'get_flattened_data') else sum(1 for p in d.getdata() if p)


if __name__ == '__main__':
    base, test = sys.argv[1], sys.argv[2]
    od = sys.argv[3] if len(sys.argv) > 3 else os.path.join(emu.WORK, 'bateria'); os.makedirs(od, exist_ok=True)
    import shutil
    rb = run(base); keep = {}
    for k, v in rb.items():
        if isinstance(v, list): keep[k] = [shutil.copy(f, os.path.join(od, 'base-%s-%02d.png' % (k, i))) for i, f in enumerate(v)]
        else: keep[k] = shutil.copy(v, os.path.join(od, 'base-%s.png' % k))
    rt = run(test); rep = {}
    for k, v in rt.items():
        if isinstance(v, list):
            tf = [shutil.copy(f, os.path.join(od, 'teste-%s-%02d.png' % (k, i))) for i, f in enumerate(v)]
            # cada quadro do teste deve ter um quadro quase idêntico na base (±2 posições: a captura é em tempo real)
            ds = sorted(min(diff(f, c) for c in keep[k][max(0, i - 3):i + 4]) for i, f in enumerate(tf))
            rep[k] = ds[len(ds) * 3 // 4]          # 75º percentil: tolera quadros capturados em fase diferente
        else:
            rep[k] = diff(keep[k], shutil.copy(v, os.path.join(od, 'teste-%s.png' % k)))
    # limites: tela estática < 600 px (cursor piscando e animação parada de sprite dão ~50-200);
    # sequência de batalha < 1500 px no 75º percentil. Quebra real (nome errado, animação faltando, travar) passa de 5000.
    ok = all(v < (1500 if k == 'batalha' else 600) for k, v in rep.items())
    json.dump(dict(base=base, teste=test, pixels_diferentes=rep, aprovado=ok), open(os.path.join(od, 'relatorio.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1)); print('APROVADO' if ok else 'REPROVADO')
