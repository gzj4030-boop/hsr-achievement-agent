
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

def dots_count():
    p = np.array(ImageGrab.grab((2185, 945, 2235, 1005)))
    return int(((p[:,:,1] > 210) & (p[:,:,2] > 190) & (p[:,:,0] < 185)).sum())

base = dots_count()
thresh = max(160, int(base * 0.78))

def djump(gap):
    down('SP'); time.sleep(0.16); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(0.16); up('SP')

def tjump(h, gap):
    down('SP'); time.sleep(h); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(h); up('SP')
    time.sleep(gap)
    down('SP'); time.sleep(h); up('SP')

def check_red():
    im = np.array(ImageGrab.grab().resize((640, 360)))
    return int(((im[140:280, 200:, 0] > 200) & (im[140:280, 200:, 1] < 80) & (im[140:280, 200:, 2] < 80)).sum())

for ti, g_long in enumerate([0.23, 0.26]):
    time.sleep(0.4)
    down('A'); time.sleep(2.1); up('A')
    time.sleep(0.15)
    down('D'); time.sleep(1.92)
    for i in range(6):
        if i == 0:
            djump(0.24)
        elif i < 3:
            tjump(0.14, 0.16)
        else:
            tjump(0.16, g_long)
        time.sleep(0.05)
        t0 = time.time()
        land = -1
        while time.time() - t0 < 1.3:
            if dots_count() >= thresh:
                land = time.time() - t0
                break
            time.sleep(0.015)
        print(f'T{ti+1} S{i+1}: land={land:.2f}')
        time.sleep(0.02)
    time.sleep(0.5)
    up('D')
    time.sleep(0.35)
    red = check_red()
    print(f'T{ti+1}_RED:', red)
    if red < 200:
        print('REACHED_PART2_GOAL!')
        break

ImageGrab.grab().resize((1280, 720)).save(r'D:\deskCtrl\_obs.jpg', quality=85)
print('DONE')
