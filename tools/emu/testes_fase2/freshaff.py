import sys, time, os, subprocess, shutil, struct
M='/tmp/claude-0/-home-user-Fftaptbr/6dcaf6bb-9c86-5e3f-87bb-4a1f8b634504/scratchpad/mgbax'
sys.path.insert(0,M)
from rsp import RSP
rom=sys.argv[1]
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
press('F3 w2.5 Up w1 x w3 x w2 x w2 x w8')
g.s.sendall(b'\x03'); g.recv(10)
ram=g.mem(0x02000000,0x40000)
subprocess.run(['pkill','-f','squashfs-root/usr/bin/mgba'],capture_output=True)
import re
for m in re.finditer(rb'[\x00-\x04]{8}(?=.{4})', ram):
    pass
# blocos de 8 bytes de afinidade seguidos de HP/HPmax plausíveis (como no estado salvo: afinidade em +0, HP em +0xC)
for o in range(0,0x40000-16,4):
    blk=ram[o:o+8]
    if all(b<=4 for b in blk) and any(b!=0 for b in blk) and blk.count(1)>=5:
        hp,mx=struct.unpack_from('<HH',ram,o+12)
        if 0<hp<=mx<1000: print(hex(0x02000000+o), blk.hex(' '), 'HP',hp,mx)
