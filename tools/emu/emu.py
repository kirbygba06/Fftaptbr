# -*- coding: utf-8 -*-
"""Controle do mGBA (Qt) sob Xvfb para testes de regressão com estados salvos.
Requer: mGBA 0.10 extraído do AppImage (env MGBA_DIR, padrão abaixo), Xvfb, python-xlib, Pillow.
Teclas do mGBA: A=x B=z Start=Return Select=BackSpace L=a R=s; F1..F9 carregam estados, Shift+F1..F9 salvam, F12 = screenshot."""
import os, sys, time, glob, subprocess, shutil
MGBA_DIR = os.environ.get('MGBA_DIR', '/tmp/claude-0/-home-user-Fftaptbr/6dcaf6bb-9c86-5e3f-87bb-4a1f8b634504/scratchpad/mgbax')
WORK = os.environ.get('EMU_WORK', MGBA_DIR)          # pasta onde ficam game.gba, game.sav, game.ssN e as capturas
DISPLAY = ':99'


def start(rom_path, sav_path=None):
    subprocess.run(['pkill', '-f', 'squashfs-root/usr/bin/mgba'], capture_output=True); time.sleep(1)
    if subprocess.run(['pgrep', 'Xvfb'], capture_output=True).returncode:
        subprocess.Popen(['Xvfb', DISPLAY, '-screen', '0', '800x600x24'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    if os.path.abspath(rom_path) != os.path.join(WORK, 'game.gba'): shutil.copy(rom_path, os.path.join(WORK, 'game.gba'))
    if sav_path: shutil.copy(sav_path, os.path.join(WORK, 'game.sav'))
    for f in glob.glob(os.path.join(WORK, 'game-*.png')): os.remove(f)
    env = dict(os.environ, DISPLAY=DISPLAY, LD_LIBRARY_PATH='%s/squashfs-root/usr/lib:%s/stub' % (MGBA_DIR, MGBA_DIR))
    subprocess.Popen([os.path.join(MGBA_DIR, 'squashfs-root/usr/bin/mgba-qt'), '-C', 'hwaccelVideo=0', '-C', 'mute=1', '-C', 'audioSync=0',
                      '-C', 'videoSync=1', '-C', 'fpsTarget=60', os.path.join(WORK, 'game.gba')],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env, cwd=WORK)
    time.sleep(7)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    os.environ['DISPLAY'] = DISPLAY
    global keys
    import importlib; keys = importlib.import_module('keys'); importlib.reload(keys); keys.focus()


def press(seq, hold=0.12, gap=0.5):
    """seq = 'x Down*2 w1.5 F2' (w = espera em segundos, *n = repetir)."""
    for tok in seq.split():
        if tok.startswith('w'): time.sleep(float(tok[1:])); continue
        n = 1
        if '*' in tok: tok, n = tok.split('*'); n = int(n)
        for _ in range(n): keys.press(tok, hold); time.sleep(gap)


def shot():
    keys.press('F12', 0.04); time.sleep(0.6)
    return max(glob.glob(os.path.join(WORK, 'game-*.png')), key=os.path.getmtime)


def burst(n, every=0.28):
    for _ in range(n): time.sleep(every); keys.press('F12', 0.04)
    time.sleep(1)
    return sorted(glob.glob(os.path.join(WORK, 'game-*.png')), key=os.path.getmtime)[-n:]


def stop():
    subprocess.run(['pkill', '-f', 'squashfs-root/usr/bin/mgba'], capture_output=True)
