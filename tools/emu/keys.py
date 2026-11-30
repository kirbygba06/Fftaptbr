from Xlib import X, display, XK
from Xlib.ext import xtest
import time
d=display.Display(':99')
def find_win():
    def walk(w):
        for c in w.query_tree().children:
            try:
                n=c.get_wm_name()
                if n and 'mGBA - ' in n: return c
            except Exception: pass
            r=walk(c)
            if r: return r
    return walk(d.screen().root)
win=find_win()
def press(keysym,hold=0.08):
    kc=d.keysym_to_keycode(XK.string_to_keysym(keysym))
    xtest.fake_input(d,X.KeyPress,kc); d.sync(); time.sleep(hold)
    xtest.fake_input(d,X.KeyRelease,kc); d.sync()
def focus():
    win.set_input_focus(X.RevertToParent,X.CurrentTime); d.sync()
def combo(mod,key,hold=0.12):
    km=d.keysym_to_keycode(XK.string_to_keysym(mod)); kk=d.keysym_to_keycode(XK.string_to_keysym(key))
    xtest.fake_input(d,X.KeyPress,km); d.sync(); time.sleep(0.05)
    xtest.fake_input(d,X.KeyPress,kk); d.sync(); time.sleep(hold)
    xtest.fake_input(d,X.KeyRelease,kk); d.sync(); time.sleep(0.05)
    xtest.fake_input(d,X.KeyRelease,km); d.sync()
