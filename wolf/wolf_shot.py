"""ウディタの Game.exe を起こし、キーを順に押して、各段の画面を撮る。
使い方: python -I -X utf8 wolf_shot.py <ゲームのフォルダ> <出力の頭> <手順>
手順: "wait:3,key:RETURN,wait:4,shot:after_start,key:RETURN,wait:1,shot:msg2"
"""
import sys, time, subprocess, ctypes, ctypes.wintypes as W, os
from PIL import ImageGrab
ctypes.windll.shcore.SetProcessDpiAwareness(2)
u32 = ctypes.windll.user32
VK = {"RETURN":0x0D, "SPACE":0x20, "Z":0x5A, "X":0x58, "ESCAPE":0x1B,
      "UP":0x26, "DOWN":0x28, "LEFT":0x25, "RIGHT":0x27}
class KI(ctypes.Structure):
    _fields_=[("wVk",W.WORD),("wScan",W.WORD),("dwFlags",W.DWORD),("time",W.DWORD),("dwExtraInfo",ctypes.c_size_t)]
class INP(ctypes.Structure):
    class _U(ctypes.Union): _fields_=[("ki",KI),("pad",ctypes.c_byte*32)]
    _anonymous_=("u",); _fields_=[("type",W.DWORD),("u",_U)]
def key(name, hold=0.08):
    vk = VK[name]; sc = u32.MapVirtualKeyW(vk, 0)
    for fl in (0x0008, 0x0008|0x0002):   # KEYEVENTF_SCANCODE, +KEYUP
        i = INP(); i.type = 1; i.ki = KI(0, sc, fl, 0, 0)
        u32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INP)); time.sleep(hold)
def windows_of(pid):
    out=[]
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(h, l):
        p=W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value==pid and u32.IsWindowVisible(h): out.append(h)
        return True
    u32.EnumWindows(cb, 0); return out
def front(h):
    fg = u32.GetForegroundWindow()
    t1 = u32.GetWindowThreadProcessId(fg, None); t2 = u32.GetWindowThreadProcessId(h, None)
    u32.AttachThreadInput(t1, t2, True); u32.ShowWindow(h, 9); u32.SetForegroundWindow(h); u32.AttachThreadInput(t1, t2, False)
    return u32.GetForegroundWindow() == h
def client_box(h):
    r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r)); pt = W.POINT(0,0); u32.ClientToScreen(h, ctypes.byref(pt))
    return (pt.x, pt.y, pt.x + r.right, pt.y + r.bottom)
def printwindow(h):
    from PIL import Image
    r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r)); w, hh = r.right, r.bottom
    if w <= 0 or hh <= 0: return None
    g = ctypes.windll.gdi32
    hdc = u32.GetDC(h); mdc = g.CreateCompatibleDC(hdc); bmp = g.CreateCompatibleBitmap(hdc, w, hh); g.SelectObject(mdc, bmp)
    ok = u32.PrintWindow(h, mdc, 1 | 2)  # PW_CLIENTONLY | PW_RENDERFULLCONTENT
    class BIH(ctypes.Structure):
        _fields_=[("biSize",W.DWORD),("biWidth",W.LONG),("biHeight",W.LONG),("biPlanes",W.WORD),("biBitCount",W.WORD),("biCompression",W.DWORD),("biSizeImage",W.DWORD),("biXPelsPerMeter",W.LONG),("biYPelsPerMeter",W.LONG),("biClrUsed",W.DWORD),("biClrImportant",W.DWORD)]
    bi = BIH(ctypes.sizeof(BIH), w, -hh, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * hh * 4)
    g.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    g.DeleteObject(bmp); g.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
    if not ok: return None
    return Image.frombuffer("RGBA", (w, hh), buf, "raw", "BGRA", 0, 1).convert("RGB")
def main(gdir, head, steps):
    p = subprocess.Popen([os.path.join(gdir, "Game.exe")], cwd=gdir, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log=[]; h=None
    try:
        for _ in range(60):
            ws = windows_of(p.pid)
            if ws: h = ws[0]; break
            time.sleep(0.25)
        if not h: print("窓が出なかった"); return 2
        for st in steps.split(","):
            k, v = st.split(":", 1)
            if k == "wait": time.sleep(float(v))
            elif k == "key":
                ok = front(h); key(v); log.append(f"key {v} front={ok}")
            elif k == "shot":
                front(h); time.sleep(0.15); box = client_box(h)
                path = f"{head}_{v}.png"; img = printwindow(h)
                how = "printwindow"
                if img is None or img.getextrema() in (((0,0),(0,0),(0,0)),):
                    img = ImageGrab.grab(bbox=box, all_screens=True); how = "screen"
                img.save(path); log.append(f"shot {path} box={box} how={how} extrema={img.getextrema()}")
            elif k == "full":
                ImageGrab.grab(all_screens=True).save(f"{head}_{v}.png"); log.append(f"full {head}_{v}.png")
        print("\n".join(log)); return 0
    finally:
        p.kill()
if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
