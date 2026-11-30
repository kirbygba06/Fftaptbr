import sys, time, os, subprocess, shutil, struct
M='/tmp/claude-0/-home-user-Fftaptbr/6dcaf6bb-9c86-5e3f-87bb-4a1f8b634504/scratchpad/mgbax'
sys.path.insert(0,M)
from rsp import RSP
BAT='Down x Down x Down Down x Right Right Right x x w0.6 x'
def one(v, elem_bytes=None, hp=int(os.environ.get("HP","15"))):
    subprocess.run(['pkill','-f','squashfs-root/usr/bin/mgba'],capture_output=True); time.sleep(1)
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
    press('F2 w3')
    g.s.sendall(b'\x03'); g.recv(10)
    eb = bytes(elem_bytes) if elem_bytes else bytes([v]*8)
    g.cmd('M%x,8:%s'%(0x020033f0, eb.hex()))
    g.cmd('M%x,4:%s'%(0x020033fc, struct.pack('<HH',hp,max(hp,27)).hex()))
    chk=g.mem(0x020033f0,16).hex(' ')
    g.send('c'); time.sleep(0.3)
    press(BAT); time.sleep(9)
    g.s.sendall(b'\x03'); g.recv(10)
    after=struct.unpack('<H',g.mem(0x020033fc,2))[0]
    subprocess.run(['pkill','-f','squashfs-root/usr/bin/mgba'],capture_output=True)
    return chk, after
if __name__=='__main__':
    shutil.copy('../v2_32.gba', M+'/game.gba')
    for a in sys.argv[1:]:
        if ',' in a:
            eb=[int(x) for x in a.split(',')]; chk,after=one(None,eb)
        else:
            chk,after=one(int(a))
        print('valor',a,'HP 15 ->',after,'|',chk,flush=True)
