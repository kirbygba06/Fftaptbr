import sys, os, shutil, time
sys.path.insert(0, '/home/user/Fftaptbr/tools/emu')
import emu
from PIL import Image
rom, seq, n, tag = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
emu.start(rom)
for part in seq.split(' | '): emu.press(part)
fr = emu.burst(n, 0.25)
emu.stop()
ims = [Image.open(f) for f in fr]; w, h = ims[0].size
sheet = Image.new('RGB', (w * 8, h * ((len(ims) + 7) // 8)))
for i, im in enumerate(ims): sheet.paste(im, ((i % 8) * w, (i // 8) * h))
sheet.save('burst_%s.png' % tag)
os.makedirs('burst_' + tag, exist_ok=True)
for i, f in enumerate(fr): shutil.copy(f, 'burst_%s/%02d.png' % (tag, i))
