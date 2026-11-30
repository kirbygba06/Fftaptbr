import sys, time, os, subprocess, shutil, struct
M='/tmp/claude-0/-home-user-Fftaptbr/6dcaf6bb-9c86-5e3f-87bb-4a1f8b634504/scratchpad/mgbax'
sys.path.insert(0,M)
from rsp import RSP
rom=sys.argv[1]; seq=sys.argv[2]
subprocess.run(['pkill','-f','squashfs-root/usr/bin/mgba'],capture_output=True); time.sleep(1)
shutil.copy(rom, M+'/game.gba')
env=dict(os.environ, DISPLAY=':99', LD_LIBRARY_PATH='%s/squashfs-root/usr/lib:%s/stub'%(M,M))
subprocess.Popen([M+'/squashfs-root/usr/bin/mgba-qt','-C','hwaccelVideo=0','-C','mute=1','-C','audioSync=0','-C','videoSync=1','-C','fpsTarget=60','-g',M+'/game.gba'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=env,cwd=M)
time.sleep(6)
os.environ['DISPLAY']=':99'
import keys; keys.focus()
g=RSP(); g.cmd('?'); g.send('c'); time.sleep(1)
def press(s, gap=0.6):
    for t in s.split():
        if t.startswith('w'): time.sleep(float(t[1:])); continue
        keys.press(t,0.12); time.sleep(gap)
press('F3 w2.5'); 
g.s.sendall(b'\x03'); g.recv(10); before=g.mem(0x02000000,0x700); g.send('c'); time.sleep(0.3)
press(seq)
g.s.sendall(b'\x03'); g.recv(10); after=g.mem(0x02000000,0x700)
keys.press('F12',0.04); time.sleep(0.2)
subprocess.run(['pkill','-f','squashfs-root/usr/bin/mgba'],capture_output=True)
for base in range(0x8c,0x700,0x108):
    print(hex(0x02000000+base), before[base:base+8].hex(' '), '->', after[base:base+8].hex(' '), 'HP', struct.unpack_from('<H',after,base+12)[0])
