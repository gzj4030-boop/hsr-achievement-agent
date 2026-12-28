
import ctypes, time, numpy as np
from PIL import ImageGrab

u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
hwnd_con = k32.GetConsoleWindow()
if hwnd_con: u32.ShowWindow(hwnd_con, 6)
time.sleep(0.2)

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

def dot2():
    p = np.array(ImageGrab.grab((2205, 948, 2232, 976)))
    return int(((p[:,:,1] > 200) & (p[:,:,2] > 180) & (p[:,:,0] < 190)).sum())

def tjump(h, gap):
    down('SP'); time.sleep(h); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(h); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(h); up('SP')

def wait_land():
    time.sleep(0.04)
    t0 = time.time()
    while time.time() - t0 < 1.1:
        if dot2() > 100:
            return time.time() - t0
        time.sleep(0.012)
    return -1.0

def check_red():
    im = np.array(ImageGrab.grab().resize((640, 360)))
    return int(((im[100:280, 180:, 0] > 200) & (im[100:280, 180:, 1] < 80) & (im[100:280, 180:, 2] < 80)).sum())

trials = [
    (2.08, [(0.14,0.15),(0.17,0.16),(0.17,0.17),(0.18,0.17),(0.15,0.16)]),
    (2.08, [(0.14,0.15),(0.16,0.18),(0.17,0.19),(0.17,0.19),(0.15,0.17)]),
]

for ti, (t_edge, moves) in enumerate(trials):
    time.sleep(0.6)
    down('A'); time.sleep(2.4); up('A')
    time.sleep(0.15)
    down('D'); time.sleep(t_edge)
    ok = True
    for i, (h, g) in enumerate(moves):
        tjump(h, g)
        lt = wait_land()
        print(f'T{ti+1} S{i+1}: land={lt:.2f}')
        if lt > 0.82 or lt < 0:
            ok = False
            break
    if ok:
        time.sleep(0.5)
    up('D')
    time.sleep(0.35)
    red = check_red()
    print(f'T{ti+1}_CHECK: ok={ok} red={red}')
    if ok and red < 300:
        print('PART2_CLEARED!')
        break

ImageGrab.grab().resize((1280, 720)).save(r'D:\deskCtrl\_obs.jpg', quality=85)
print('DONE')
