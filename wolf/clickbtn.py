import sys, ctypes, ctypes.wintypes as W, psutil
u32 = ctypes.windll.user32
proc, label = sys.argv[1], sys.argv[2]
pids = [p.pid for p in psutil.process_iter(['name']) if p.info['name'].lower()==proc.lower()]
hits = []
@ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
def child(h, l):
    b = ctypes.create_unicode_buffer(256); u32.GetWindowTextW(h, b, 256)
    if b.value == label: hits.append(h)
    return True
@ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
def top(h, l):
    p = W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(p))
    if p.value in pids: u32.EnumChildWindows(h, child, 0)
    return True
u32.EnumWindows(top, 0)
print("hits", hits)
for h in hits[:1]:
    u32.PostMessageW(h, 0x00F5, 0, 0)  # BM_CLICK
    print("posted BM_CLICK")
