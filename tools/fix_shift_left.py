"""顺移候选：黑白公式图/黑块/小图 → 删引用；彩色实景图 → 保留。"""
import json, os, sqlite3, sys, csv, datetime
from PIL import Image
sys.path.insert(0, r"E:\jin\netclass")
import imgkind

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\配图错配_修复留档.csv"
APPLY = "--apply" in sys.argv

c = sqlite3.connect(DB)
d = json.load(open(r"E:\jin\netclass\data\_shift_left.json", encoding="utf-8"))


def color_ratio(p):
    im = Image.open(p).convert("RGB").resize((120, 120))
    px = list(im.getdata())
    col = sum(1 for r, g, b in px if max(r, g, b) - min(r, g, b) > 40)
    return col / len(px)


act = []
for x in d:
    qid, aid, rid, seq, png, _ = x[:6]
    p = os.path.join(MEDIA, str(rid), png)
    s = c.execute("select stem, images from questions where id=?", (qid,)).fetchone()
    s, imgs = (s[0] or "", s[1] or "[]")
    try:
        im = Image.open(p); w, h = im.size
    except Exception:
        act.append((qid, png, "缺文件", 0)); continue
    k = imgkind.kind(p)
    ref = ("图" in s) or ("下列" in s) or ("选项" in s)
    cr = color_ratio(p)
    reason = None
    if k == "hide":
        reason = "黑块/空白图"
    elif not ref and w * h <= 60000 and 0.4 <= w / max(h, 1) <= 2.5:
        reason = "无引用小图"
    elif not ref and w > 300 and cr < 0.05:
        reason = "无引用黑白大图"
    if reason:
        act.append((qid, png, reason, round(cr, 2)))

print("待删 %d 条" % len(act))
from collections import Counter
print(Counter(x[2] for x in act))
for x in act[:10]:
    print("  #%s %s %s cr=%s" % x)

if not APPLY:
    print("[dry-run]"); sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for qid, png, reason, cr in act:
    row = c.execute("select images from questions where id=?", (qid,)).fetchone()
    if not row or not row[0]:
        continue
    old = row[0]
    try:
        arr = json.loads(old)
    except Exception:
        continue
    if png not in arr:
        continue
    arr.remove(png)
    c.execute("update questions set images=? where id=?", (json.dumps(arr, ensure_ascii=False), qid))
    log.append([qid, "删多余配图:" + reason, old, json.dumps(arr, ensure_ascii=False), "", ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已删引用 %d 条" % len(log))
