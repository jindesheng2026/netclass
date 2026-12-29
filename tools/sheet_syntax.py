"""顺移候选·语法位打分前 N 条，生成联系表：题号 / 双空格上下文 / 候选图 / 下一题开头。"""
import sys, os, csv, sqlite3, json
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, r"E:\jin\netclass")
ROOT = r"E:\jin\netclass"
MEDIA = os.path.join(ROOT, "data", "media")
OUT = os.path.join(ROOT, "data", "export", "_syntax40.png")

def F(sz, bold=False):
    for p in (r"C:\Windows\Fonts\msyhbd.ttc" if bold else r"C:\Windows\Fonts\msyh.ttc",
              r"C:\Windows\Fonts\simhei.ttf"):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

f_id, f_txt, f_small = F(22, True), F(18), F(15)

rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "export", "顺移候选_语法位打分.csv"),
                                encoding="utf-8-sig")))
rows = [r for r in rows if int(r["分"]) >= 2][:40]

CW, CH = 1200, 250
TITLE_H = 60
sheet = Image.new("RGB", (CW * 2, TITLE_H + CH * ((len(rows) + 1) // 2)), "white")
d = ImageDraw.Draw(sheet)
d.text((20, 16), "顺移候选·语法位打分 ≥2（40 条）：左=本题题干(▯处缺图)  右=候选图 / 下一题开头", font=F(26, True), fill="black")

for i, r in enumerate(rows):
    x0 = (i % 2) * CW
    y0 = TITLE_H + (i // 2) * CH
    d.rectangle([x0, y0, x0 + CW - 6, y0 + CH - 6], outline="#cccccc")

    sc, bid, aid, rid = r["分"], r["B题"], r["A题"], r["资源"]
    d.text((x0 + 10, y0 + 8), f"#{bid}  资源{rid}  分{sc}  {r['命中']}", font=f_id, fill="#1a56c4")

    # 题干：双空格处画红框 ▯
    c = sqlite3.connect(os.path.join(ROOT, "data", "app.db")); c.row_factory = sqlite3.Row
    stem = c.execute("SELECT stem FROM questions WHERE id=?", (int(bid),)).fetchone()
    ast = c.execute("SELECT stem FROM questions WHERE id=?", (int(aid),)).fetchone()
    c.close()
    s = (stem["stem"] or "")[:110]
    s = s.replace("【IMG:", "[IMG").replace("】", "]")
    d.text((x0 + 10, y0 + 38), s[:52], font=f_txt, fill="#222")
    if len(s) > 52:
        d.text((x0 + 10, y0 + 62), s[52:104], font=f_txt, fill="#222")

    # 上下文高亮
    d.text((x0 + 10, y0 + 92), f"左：「{r['左语境'][-12:]}」  右：「{r['右语境'][:12]}」",
           font=f_small, fill="#c0392b")

    # 候选图
    p = os.path.join(MEDIA, rid, r["B题"] and "")
    # 图名在 csv 没存，回查 _shift2.json
    try:
        sh = {x[0]: x for x in json.load(open(os.path.join(ROOT, "data", "_shift2.json")))}
        fn = sh[int(bid)][4]
    except Exception:
        fn = ""
    ip = os.path.join(MEDIA, rid, fn)
    bx, by = x0 + 10, y0 + 120
    if fn and os.path.exists(ip):
        try:
            im = Image.open(ip).convert("RGB")
            im.thumbnail((520, 110))
            sheet.paste(im, (bx, by))
            d.rectangle([bx - 2, by - 2, bx + im.width + 1, by + im.height + 1], outline="#e8847a")
            d.text((bx + im.width + 8, by), fn, font=f_small, fill="#666")
        except Exception:
            d.text((bx, by), "读图失败", font=f_small, fill="red")
    else:
        d.text((bx, by), f"缺图 {fn}", font=f_small, fill="red")

    # 下一题开头
    if ast:
        d.text((x0 + 600, y0 + 128), "下一题:", font=f_small, fill="#2e7d4f")
        t = (ast["stem"] or "")[:40].replace("【IMG:", "[IMG").replace("】", "]")
        d.text((x0 + 600, y0 + 150), t[:34], font=f_small, fill="#2e7d4f")
        if len(t) > 34:
            d.text((x0 + 600, y0 + 170), t[34:68], font=f_small, fill="#2e7d4f")

sheet.save(OUT)
print(OUT, len(rows))
