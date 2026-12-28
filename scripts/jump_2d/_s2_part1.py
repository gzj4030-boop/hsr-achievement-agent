
import ctypes, time, numpy as np
from PIL import ImageGrab

u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
hwnd_con = k32.GetConsoleWindow()
if hwnd_con: u32.ShowWindow(hwnd_con, 6)
time.sleep(0.2)

def get_fg():
    h = u32.GetForegroundWindow()
    buf = ctypes.create_unicode_buffer(256)
    u32.GetWindowTextW(h, buf, 256)
    return buf.value
assert '崩坏：星穹铁道' in get_fg(), f'FG={get_fg()}'

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', ctypes.c_ushort), ('wScan', ctypes.c_ushort), ('dwFlags', ctypes.c_ulong), ('time', ctypes.c_ulong), ('dwExtraInfo', ctypes.c_void_p)]
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', ctypes.c_long), ('dy', ctypes.c_long), ('mouseData', ctypes.c_ulong), ('dwFlags', ctypes.c_ulong), ('time', ctypes.c_ulong), ('dwExtraInfo', ctypes.c_void_p)]
class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [('uMsg', ctypes.c_ulong), ('wParamL', ctypes.c_ushort), ('wParamH', ctypes.c_ushort)]
class INPUT_UNION(ctypes.Union):
    _fields_ = [('ki', KEYBDINPUT), ('mi', MOUSEINPUT), ('hi', HARDWAREINPUT)]
class INPUT(ctypes.Structure):
    _fields_ = [('type', ctypes.c_ulong), ('ii', INPUT_UNION)]

SC = {'A':0x1E,'D':0x20,'SP':0x39}
def down(k): u32.SendInput(1, ctypes.byref(INPUT(type=1, ii=INPUT_UNION(ki=KEYBDINPUT(0, SC[k], 0x0008, 0, None)))), ctypes.sizeof(INPUT))
def up(k): u32.SendInput(1, ctypes.byref(INPUT(type=1, ii=INPUT_UNION(ki=KEYBDINPUT(0, SC[k], 0x000A, 0, None)))), ctypes.sizeof(INPUT))

cx, cy = 2196, 986
def dot_on():
    p = np.array(ImageGrab.grab((cx-5, cy-5, cx+6, cy+6)))
    return ((p[:,:,1] > 170) & (p[:,:,2] > 170)).sum() > 8

def check_goal():
    im = np.array(ImageGrab.grab().resize((640, 360)))
    # Yellow one-way platform above player (y: 60..240)
    yel = ((im[60:240, :, 0] > 200) & (im[60:240, :, 1] > 200) & (im[60:240, :, 2] < 80)).sum()
    # Pink start door on left
    pink = ((im[150:260, :320, 0] > 210) & (im[150:260, :320, 1] < 130) & (im[150:260, :320, 2] > 170)).sum()
    return yel, pink

def djump(gap):
    down('SP'); time.sleep(0.16); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(0.16); up('SP')

# Parameter sets: (t_edge, [(gap, wait_after_land), ...])
trials = [
    (1.40, [(0.22,0.05),(0.22,0.05),(0.22,0.05),(0.22,0.01),(0.26,0.03),(0.26,0.02),(0.26,0.03),(0.24,0.0)]),
    (1.43, [(0.21,0.06),(0.21,0.06),(0.21,0.06),(0.22,0.01),(0.28,0.02),(0.28,0.02),(0.28,0.02),(0.25,0.0)]),
]

t_start = time.time()
for ti, (t_edge, cfgs) in enumerate(trials):
    if time.time() - t_start > 13.5:
        break
    time.sleep(0.5)
    down('A'); time.sleep(1.3); up('A')
    time.sleep(0.15)
    down('D'); time.sleep(t_edge)
    ok = True
    for i, (g, w) in enumerate(cfgs):
        djump(g)
        time.sleep(0.08)
        mid = dot_on()
        t0 = time.time()
        land = -1
        while time.time() - t0 < 1.2:
            if dot_on():
                land = time.time() - t0
                break
            time.sleep(0.015)
        print(f'T{ti+1} S{i+1}: mid={mid} land={land:.2f}')
        if mid or land < 0.08:
            ok = False
            break
        if w > 0:
            time.sleep(w)
    if ok:
        time.sleep(0.55)
    up('D')
    time.sleep(0.35)
    yel, pink = check_goal()
    print(f'T{ti+1}_CHECK: yel={yel} pink={pink}')
    if yel > 200 and pink < 30:
        print('REACHED_GOAL!')
        break

ImageGrab.grab().resize((1280, 720)).save(r'D:\deskCtrl\_obs.jpg', quality=85)
print('DONE')
