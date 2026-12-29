# -*- coding: utf-8 -*-
"""把已裁出的题块拼成目视对照图：每格 = 标签条（qid/卷/题号/类型/题干）+ 原卷题块图。"""
import os, sys, json, sqlite3, math
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'data', 'export', '_sym_frag_state.json')
OUT = os.path.join(BASE, 'data', 'export')
REV = os.path.join(BASE, 'data', 'media', 'review')

FONT_PATH = r'C:\Windows\Fonts\msyh.ttc'
try:
    F = ImageFont.truetype(FONT_PATH, 20)
    FS = ImageFont.truetype(FONT_PATH, 17)
except Exception:
    F = FS = ImageFont.load_default()

CELL_W = 940          # 每格宽
IMG_W = CELL_W - 24   # 图区宽
MAX_IMG_H = 230       # 图区限高
COLS = 2
ROWS = 5              # 每张 10 条


def wrap(s, font, width):
    out, line = [], u''
    for ch in s:
        if font.getlength(line + ch) > width:
            out.append(line)
            line = ch
        else:
            line += ch
    if line:
        out.append(line)
    return out


def cell(v):
    img = None
    p = os.path.join(REV, v['img']) if v.get('img') else None
    if p and os.path.exists(p):
        try:
            img = Image.open(p).convert('RGB')
        except Exception:
            img = None
    head = u'q%s ｜ 卷%s ｜ 原卷题号%s ｜ %s' % (v['id'], v['rid'], v['src_seq'] or v['seq'], v['kind'])
    stem = v['stem'][:60]
    lines = wrap(u'题干：' + stem, FS, IMG_W)
    head_h = 26 * (1 + len(lines)) + 10
    if img:
        ih = int(img.height * IMG_W / max(1, img.width))
        ih = min(ih, MAX_IMG_H)
    else:
        ih = 60
    h = head_h + ih + 10
    cv = Image.new('RGB', (CELL_W, h), 'white')
    d = ImageDraw.Draw(cv)
    d.rectangle([0, 0, CELL_W - 1, h - 1], outline=(200, 200, 200))
    d.text((10, 6), head, fill=(30, 30, 30), font=F)
    for i, ln in enumerate(lines):
        d.text((10, 32 + 26 * i), ln, fill=(120, 60, 0), font=FS)
    if img:
        im2 = img.resize((IMG_W, ih)) if (img.width != IMG_W or img.height != ih) else img
        cv.paste(im2, (12, head_h))
    else:
        d.text((12, head_h + 10), u'（该题没裁出题块，见清单）', fill=(160, 60, 60), font=FS)
    return cv


def main():
    st = json.load(open(STATE, encoding='utf-8'))
    items = [v for v in st.values() if v.get('ok')]
    items.sort(key=lambda v: (v['kind'], v['rid'], v['id']))
    per = COLS * ROWS
    pages = int(math.ceil(len(items) / per))
    for pg in range(pages):
        chunk = items[pg * per:(pg + 1) * per]
        cells = [cell(v) for v in chunk]
        rh = []
        for r in range(0, len(cells), COLS):
            row = cells[r:r + COLS]
            rh.append(max(c.height for c in row))
        W = COLS * CELL_W
        H = sum(rh) + 34
        cv = Image.new('RGB', (W, H), 'white')
        d = ImageDraw.Draw(cv)
        d.text((16, 8), u'纯符号残片目视核对 第%d/%d张（共%d条中能裁出题块的%d条）' % (pg + 1, pages, len(st), len(items)),
               fill=(0, 0, 0), font=F)
        y = 34
        i = 0
        for r in range(0, len(cells), COLS):
            row = cells[r:r + COLS]
            x = 0
            for c in row:
                cv.paste(c, (x, y))
                x += CELL_W
            y += rh[i]
            i += 1
        fn = os.path.join(OUT, u'符号残片目视_第%d张.png' % (pg + 1))
        cv.save(fn)
        print(fn, cv.size)


if __name__ == '__main__':
    main()
