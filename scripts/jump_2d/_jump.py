
import ctypes, time, sys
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

SC = {'W':0x11,'A':0x1E,'S':0x1F,'D':0x20,'F':0x21,'SP':0x39,'ESC':0x01,'1':0x02,'2':0x03,'M':0x32}

def down(k):
    u32.SendInput(1, ctypes.byref(INPUT(type=1, ii=INPUT_UNION(ki=KEYBDINPUT(0, SC[k], 0x0008, 0, None)))), ctypes.sizeof(INPUT))
def up(k):
    u32.SendInput(1, ctypes.byref(INPUT(type=1, ii=INPUT_UNION(ki=KEYBDINPUT(0, SC[k], 0x000A, 0, None)))), ctypes.sizeof(INPUT))
def snap(name='_obs.jpg'):
    ImageGrab.grab().resize((1280, 720)).save(r'D:\deskCtrl\\' + name, quality=85)

exec(sys.argv[1])
snap()
print('DONE')
