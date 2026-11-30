import sys, os, shutil, time
sys.path.insert(0, '/home/user/Fftaptbr/tools/emu')
import emu
from PIL import Image, ImageChops
rom = sys.argv[1]; load = sys.argv[2]; save = sys.argv[3]; after = sys.argv[4:]
ref = Image.open('ref_menu.png').convert('RGB').crop((0, 110, 70, 160))
emu.start(rom)
emu.press(load)
ok = False
for i in range(40):
    f = emu.shot(); im = Image.open(f).convert('RGB').crop((0, 110, 70, 160))
    d = ImageChops.difference(im, ref).convert('L').point(lambda v: 255 if v > 30 else 0)
    n = sum(1 for p in d.getdata() if p)
    if n < 150: ok = True; break
    time.sleep(1)
print('menu' if ok else 'sem menu', i, n)
emu.keys.combo('Shift_L', save); time.sleep(1.5)
shots = []
for s in after:
    for part in s.split(' | '): emu.press(part)
    shots.append(emu.shot())
emu.stop()
if shots:
    ims = [Image.open(f) for f in shots]; w, h = ims[0].size
    cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new('RGB', (w * cols, h * rows))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.resize((w * cols * 2, h * rows * 2), Image.NEAREST).save('nav.png')
    for i, f in enumerate(shots): shutil.copy(f, 'nav_%02d.png' % i)
