import sys, time, subprocess, pathlib
try:
    from playwright.sync_api import sync_playwright
    which = "playwright"
except ImportError:
    from patchright.sync_api import sync_playwright
    which = "patchright"
game = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2]); port = 8743
srv = subprocess.Popen([sys.executable, "-I", "-m", "http.server", str(port), "--bind", "127.0.0.1"], cwd=game,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
logs = []
try:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=["--autoplay-policy=no-user-gesture-required", "--mute-audio"])
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}"))
        pg.on("pageerror", lambda e: logs.append(f"pageerror: {e}"))
        pg.goto(f"http://127.0.0.1:{port}/index.html?smoke=1")
        time.sleep(4); pg.screenshot(path=str(out / "smoke_a.png"))
        pg.mouse.click(640, 360); time.sleep(4); pg.screenshot(path=str(out / "smoke_b.png"))
        pg.mouse.click(640, 360); time.sleep(4); pg.screenshot(path=str(out / "smoke_c.png"))
        b.close()
finally:
    srv.terminate()
print("engine:", which)
print("\n".join(logs[-15:]))
