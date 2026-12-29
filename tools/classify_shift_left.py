"""顺移候选分类：B 侧多余图（黑块/单字/短公式/无引用几何图）→ 删引用。"""
import json, os, sqlite3, sys
from PIL import Image
sys.path.insert(0, r"E:\jin\netclass")
import imgkind

DB = r"E:\jin\netclass\data\app.db"
MEDIA = r"E:\jin\netclass\data\media"
c = sqlite3.connect(DB)
d = json.load(open(r"E:\jin\netclass\data\_shift_left.json", encoding="utf-8"))

buckets = {"hide": [], "small": [], "wide": [], "kept": []}
for x in d:
    qid, aid, rid, seq, png, _ = x[:6]
    s = c.execute("select stem from questions where id=?", (qid,)).fetchone()
    s = (s[0] if s else "") or ""
    p = os.path.join(MEDIA, str(rid), png)
    try:
        im = Image.open(p); w, h = im.size
    except Exception:
        buckets["hide"].append((qid, aid, png, "缺文件")); continue
    k = imgkind.kind(p)
    ref = ("图" in s) or ("下列" in s) or ("选项" in s)
    if k == "hide":
        buckets["hide"].append((qid, aid, png, "%dx%d hide" % (w, h)))
    elif not ref:
        if w * h <= 60000 and 0.4 <= w / max(h, 1) <= 2.5:
            buckets["small"].append((qid, aid, png, "%dx%d 无引用小图" % (w, h)))
        elif w > 300:
            buckets["wide"].append((qid, aid, png, "%dx%d 无引用宽图" % (w, h)))
        else:
            buckets["kept"].append((qid, aid, png, "%dx%d" % (w, h)))
    else:
        buckets["kept"].append((qid, aid, png, "%dx%d 有引用" % (w, h)))

for k, v in buckets.items():
    print("%-6s %3d  %s" % (k, len(v), v[:3]))
json.dump({k: v for k, v in buckets.items()}, open(r"E:\jin\netclass\data\_shift_cls.json", "w", encoding="utf-8"), ensure_ascii=False)
