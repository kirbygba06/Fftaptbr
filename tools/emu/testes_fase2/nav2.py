import sys, os, shutil, time
sys.path.insert(0, '/home/user/Fftaptbr/tools/emu')
import emu
from PIL import Image
rom = sys.argv[1]; steps = sys.argv[2:]
emu.start(rom)
shots = []
for s in steps:
    for part in s.split(' | '):
        if part.startswith('SAVE'): emu.keys.combo('Shift_L', 'F' + part[4:]); time.sleep(1.5)
        else: emu.press(part)
    shots.append(emu.shot())
emu.stop()
ims = [Image.open(f) for f in shots]; w, h = ims[0].size
cols = min(4, len(ims)); rows = (len(ims) + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet = sheet.resize((w * cols * 2, h * rows * 2), Image.NEAREST); sheet.save('nav.png')
for i, f in enumerate(shots): shutil.copy(f, 'nav_%02d.png' % i)
