# -*- coding: utf-8 -*-
"""根号矢量重建：4 格目视证据图"""
import os, sys, csv, sqlite3, textwrap
from PIL import Image, ImageDraw, ImageFont
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK

FONT = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 19)
FONT_B = ImageFont.truetype(r"C:\Windows\Fonts\msyhbd.ttc", 22)
FONT_S = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 16)
W = 1780
PAD = 22
OUT = os.path.join(BASE, "data", "export", "根号矢量重建_dry_20261212.png")

conn = sqlite3.connect(os.path.join(BASE, "data", "app.db"))
conn.execute('PRAGMA busy_timeout=300000')

dry = {r['qid']: r for r in csv.DictReader(
    open(os.path.join(BASE, "data", "export", "根号重建_dry_20261212.csv"), encoding='utf-8-sig') )}

CASES = [
    (737572, 1943475, u"① 单层根号：矢量重建成功", u"2024-m + m-2025 = m", None),
    (737941, 1953319, u"② 单层根号：矢量重建成功", u"若 √(x-2025) 在实数范围内有意义…", None),
    (737982, 1955072, u"③ 被开方数是分式：重建失败（字母交错）", u"若式子 √((x-1)/(x-3)) 在实数范围内有意义…", None),
]
q736 = [int(k) for k, v in dry.items() if v['rid'] == '736586']
if q736:
    CASES.append((736586, q736[0], u"④ 公式转图卷：根号在嵌入 PNG 里，矢量法无效", u"（题面公式整块是图片，无矢量图元）", None))

FIXED = {1943475: u"14．已知实数m满足，|2024-m|+√(m-2025)=m那么m-2024^2的值为（） A．-2025B．2025C．2024D．-2024"}
IMG_W = 640


def qobj(qid):
    r = conn.execute('select id,resource_id,seq,stem,options,answer,images from questions where id=?', (qid,)).fetchone()
    if not r:
        return None
    return dict(id=r[0], resource_id=r[1], seq=r[2], stem=r[3], options=r[4], answer=r[5], images=r[6])


def crop(rid, qid):
    q = qobj(qid)
    if not q:
        return None
    fn = RK.render_crop(rid, q)
    if not fn:
        return None
    p = os.path.join(RK.CACHE, fn)
    return Image.open(p).convert("RGB") if os.path.exists(p) else None


def wrap(s, w, font):
    out = []
    for para in (s or u'').split(u'\n'):
        line = u''
        for ch in para:
            if font.getlength(line + ch) > w:
                out.append(line)
                line = ch
            else:
                line += ch
        out.append(line)
    return out


blocks = []
for rid, qid, title, expect, _ in CASES:
    img = crop(rid, qid)
    stem = (qobj(qid) or {}).get('stem') or u''
    rb = FIXED.get(qid) or dry.get(str(qid), {}).get(u'重建题干') or u'（未在 dry 台账）'
    tw = W - IMG_W - PAD * 3
    lines = []
    lines.append((u'原卷：' + expect, FONT_S, (30, 30, 30)))
    lines.append((u'库内：' + stem.replace(u'\n', u' ')[:180], FONT_S, (190, 40, 40)))
    lines.append((u'重建：' + rb.replace(u'\n', u' ')[:180], FONT, (10, 120, 40)))
    ih = img.height if img else 120
    th = sum(len(wrap(t, tw, f)) * (f.size + 8) + 6 for t, f, c in lines)
    blocks.append(dict(title=title, img=img, lines=lines, tw=tw, ih=max(ih, th, 140), th=th))

H = PAD
for b in blocks:
    H += 42 + b['ih'] + 24
H += 40

canvas = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(canvas)
y = PAD
for b in blocks:
    d.text((PAD, y), b['title'], font=FONT_B, fill=(20, 60, 140))
    y += 42
    if b['img']:
        w2 = min(IMG_W, b['img'].width)
        im = b['img']
        if im.width > w2:
            im = im.resize((w2, int(im.height * w2 / im.width)), Image.LANCZOS)
        canvas.paste(im, (PAD, y))
        d.rectangle([PAD, y, PAD + im.width, y + im.height], outline=(200, 200, 200))
    else:
        d.rectangle([PAD, y, PAD + IMG_W, y + 100], outline=(220, 120, 120))
        d.text((PAD + 10, y + 40), u"原卷裁块缺失", font=FONT, fill=(200, 0, 0))
    ty = y
    tx = PAD + IMG_W + PAD
    for t, f, c in b['lines']:
        for ln in wrap(t, b['tw'], f):
            d.text((tx, ty), ln, font=f, fill=c)
            ty += f.size + 8
        ty += 6
    y += max(b['ih'], ty - y) + 24
    d.line([(PAD, y - 10), (W - PAD, y - 10)], fill=(225, 225, 225), width=1)

canvas.save(OUT)
print(OUT, canvas.size)
