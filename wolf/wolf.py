"""ウディタ（WOLF RPGエディター）を外から扱う口。人とエージェントの共通。
  python -I -X utf8 wolf/wolf.py export  [--target ALL|BASIC|MAP]   … Data → Data_AutoTXT（公式 -txtoutput）
  python -I -X utf8 wolf/wolf.py import  [--target ALL|BASIC|MAP]   … Data_AutoTXT → Data（公式 -txtinput）
  python -I -X utf8 wolf/wolf.py slots   [--out out/slots.json]     … 文章の置き場所の一覧（マップ/イベント/ページ/行・コモン）
  python -I -X utf8 wolf/wolf.py shot <名前> "<手順>"               … Game.exe を起こしてキーを押し、画面を撮る
既定のゲームはこのフォルダの game/（--game で替えられる）。書き換えは必ず Data_AutoTXT を直して import する。
"""
import argparse, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.dirname(HERE)
def ed(game, mode, target):
    exe = os.path.join(game, "Editor.exe")
    r = subprocess.run([exe, f"-txt{mode}", "-target", target, "-txt_folder", "Data_AutoTXT"], cwd=game,
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(f"{mode} target={target} exit={r.returncode}"); return r.returncode
CMD = re.compile(r'^\[(\d+)\]\[(\d+),(\d+)\]<(\d+)>\(([^)]*)\)\((.*)\)$')
def strings_of(arg):
    out, i = [], 0
    while i < len(arg):
        if arg[i] == '"':
            j = i + 1; buf = []
            while j < len(arg):
                if arg[j] == '\\' and j + 1 < len(arg): buf.append(arg[j:j+2]); j += 2; continue
                if arg[j] == '"': break
                buf.append(arg[j]); j += 1
            out.append(''.join(buf)); i = j + 1
        else: i += 1
    return out
def slots(game):
    base = os.path.join(game, "Data_AutoTXT"); res = []
    for f in sorted(os.listdir(os.path.join(base, "MapData"))):
        L = open(os.path.join(base, "MapData", f), encoding="utf-8").read().splitlines()
        ev = name = x = y = page = None; incmd = False; n = 0
        for ln, s in enumerate(L, 1):
            if s.startswith("EVENT_ID="): ev = int(s[9:]); page = -1
            elif s.startswith("EVENT_NAME="): name = s[11:]
            elif s.startswith("EVENT_X="): x = int(s[8:])
            elif s.startswith("EVENT_Y="): y = int(s[8:])
            elif s == "WoditorEvCOMMAND_START": incmd = True; page += 1; n = 0
            elif s == "WoditorEvCOMMAND_END": incmd = False
            elif incmd:
                m = CMD.match(s); n += 1
                if m and m.group(1) in ("101", "102"):
                    res.append({"id": f"map:{f.split('.')[0]}:ev{ev}:p{page}:c{n}", "kind": "文章" if m.group(1)=="101" else "選択肢",
                                "file": f"Data_AutoTXT/MapData/{f}", "line": ln, "map": f.split('.')[0], "event": ev,
                                "event_name": name, "x": x, "y": y, "page": page, "indent": int(m.group(4)),
                                "text": strings_of(m.group(6))})
    f = os.path.join(base, "BasicData", "CommonEvent.dat.Auto.txt")
    if os.path.exists(f):
        L = open(f, encoding="utf-8").read().splitlines(); cid = cname = None; incmd = False; n = 0
        for ln, s in enumerate(L, 1):
            if s.startswith("COMMON_ID="): cid = int(s[10:])
            elif s.startswith("COMMON_NAME="): cname = s[12:]
            elif s == "WoditorEvCOMMAND_START": incmd = True; n = 0
            elif s == "WoditorEvCOMMAND_END": incmd = False
            elif incmd:
                m = CMD.match(s); n += 1
                if m and m.group(1) in ("101", "102"):
                    res.append({"id": f"common:{cid}:c{n}", "kind": "文章" if m.group(1)=="101" else "選択肢",
                                "file": "Data_AutoTXT/BasicData/CommonEvent.dat.Auto.txt", "line": ln, "common": cid,
                                "common_name": cname, "indent": int(m.group(4)), "text": strings_of(m.group(6))})
    return res
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("rest", nargs="*")
    ap.add_argument("--game", default=os.path.join(LAB, "game")); ap.add_argument("--target", default="ALL"); ap.add_argument("--out")
    a = ap.parse_args()
    if a.cmd in ("export", "import"): return ed(a.game, "output" if a.cmd == "export" else "input", a.target)
    if a.cmd == "slots":
        s = slots(a.game); out = a.out or os.path.join(LAB, "out", "slots.json")
        os.makedirs(os.path.dirname(out), exist_ok=True); json.dump(s, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"slots={len(s)} → {out}"); return 0
    if a.cmd == "shot":
        sys.path.insert(0, HERE); import wolf_shot
        return wolf_shot.main(a.game, os.path.join(LAB, "out", a.rest[0]), a.rest[1])
    ap.error("cmd は export / import / slots / shot")
if __name__ == "__main__": sys.exit(main())
