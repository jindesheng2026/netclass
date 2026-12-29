# -*- coding: utf-8 -*-
"""严格档 3 条：图片本体 + 本题/上题原卷裁块"""
import os, sys, csv, sqlite3
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

F = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 15)
FB = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 16)
SRC = os.path.join(BASE, "data", "export", "跨页串图_严格_20261212.csv")
OUT = os.path.join(BASE, "data", "export", "跨页串图_严格3_20261212.png")
MEDIA = os.path.join(BASE, "data", "media")
CW = 560

conn = sqlite3.connect(os.path.join(BASE, "data", "app.db"))
conn.execute('PRAGMA busy_timeout=300000')
rows = list(csv.DictReader(open(SRC, encoding='utf-8-sig')))


def qobj(qid):
    r = conn.execute('select id,resource_id,seq,stem,options,answer,images from questions where id=?', (qid,)).fetchone()
    return dict(id=r[0], resource_id=r[1], seq=r[2], stem=r[3], options=r[4], answer=r[5], images=r[6]) if r else None


def crop(rid, qid):
    q = qobj(qid)
    fn = RK.render_crop(rid, q)
    if not fn:
        return None
    p = os.path.join(RK.CACHE, fn)
    return Image.open(p).convert("RGB") if os.path.exists(p) else None


blocks = []
for r in rows:
    rid = int(r['rid'])
    img = None
    p = os.path.join(MEDIA, str(rid), r['串进来的图'])
    if os.path.exists(p):
        img = Image.open(p).convert("RGB")
    cq = crop(rid, int(r['qid']))
    pq = crop(rid, int(r['上题qid']))
    blocks.append((r, img, cq, pq))

H = 0
for b in blocks:
    H += 40 + 300 + 20
cv = Image.new("RGB", (CW * 3 + 40, H + 10), (255, 255, 255))
dr = ImageDraw.Draw(cv)
y = 6
for r, img, cq, pq in blocks:
    dr.text((10, y), u"#%s 卷%s seq%s  图 %s" % (r['qid'], r['rid'], r['seq'], r['串进来的图']), font=FB, fill=(20, 60, 140))
    y += 26
    for k, (im, lab) in enumerate(((img, u"图片本体"), (cq, u"本题裁块"), (pq, u"上题裁块"))):
        x = 10 + k * CW
        dr.text((x, y), lab, font=F, fill=(120, 120, 120))
        if im:
            im2 = im.copy()
            if im2.width > CW - 16:
                im2 = im2.resize((CW - 16, int(im2.height * (CW - 16) / im2.width)), Image.LANCZOS)
            if im2.height > 270:
                im2 = im2.crop((0, 0, im2.width, 270))
            cv.paste(im2, (x, y + 20))
            dr.rectangle([x, y + 20, x + im2.width, y + 20 + im2.height], outline=(210, 210, 210))
        else:
            dr.text((x, y + 24), u"（缺失）", font=F, fill=(200, 60, 60))
    y += 300 + 14
cv.save(OUT)
print(OUT, cv.size)
