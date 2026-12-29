# -*- coding: utf-8 -*-
"""抽样目视：对 _absorb_apply 明细里的题干变化题，渲染原卷该题所在区域，拼网格图。
用法: python _draw_verify.py [n]"""
import sys, re, csv, os, json
sys.path.insert(0, r'E:\jin\netclass')
import db, fitz
from PIL import Image, ImageDraw, ImageFont

OUT = r'E:\jin\netclass\data\export'
FONT = r'C:\Windows\Fonts\msyh.ttc'
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')


def load_src():
    p = os.path.join(OUT, '行切块吸附_更新明细_dry_20261213.csv')
    rows = [r for r in csv.DictReader(open(p, encoding='utf-8-sig')) if r['题干变'] == 'Y']
    # 挑不同卷、相似度中等的，覆盖面更广
    pick = []
    seen = set()
    for r in sorted(rows, key=lambda z: float(z['相似度'])):
        if r['rid'] in seen:
            continue
        seen.add(r['rid'])
        pick.append(r)
    return pick


def find_block(page, seq):
    """返回该题号所在行的 y 与下一个题号行的 y"""
    lines = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans'])
            if t.strip():
                lines.append((l['bbox'], t))
    lines.sort(key=lambda z: z[0][1])
    start = None
    for i, (bb, t) in enumerate(lines):
        m = QNO.match(t)
        if m and int(m.group(1)) == seq:
            start = i
            break
    if start is None:
        return None
    y0 = lines[start][0][1]
    y1 = page.rect.height * 0.97
    for bb, t in lines[start + 1:]:
        if QNO.match(t):
            y1 = bb[1] + 4
            break
    return y0 - 6, y1


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    pick = load_src()[:n]
    tiles = []
    for r in pick:
        rid = int(r['rid'])
        seq = int(r['seq']) if str(r['seq']).isdigit() else None
        res = db.q1('select path from resources where id=?', (rid,))
        path = res['path']
        if not os.path.isabs(path):
            path = os.path.join(r'E:\jin\netclass', path)
        if seq is None or not os.path.exists(path):
            print('skip', rid, seq, path)
            continue
        doc = fitz.open(path)
        got = None
        for pno in range(min(doc.page_count, 30)):
            page = doc[pno]
            blk = find_block(page, seq)
            if blk:
                got = (page, blk, pno)
                break
        if not got:
            print('no block', rid, seq)
            continue
        page, (y0, y1), pno = got
        clip = fitz.Rect(0, max(0, y0), page.rect.width, min(page.rect.height, y1))
        pm = page.get_pixmap(dpi=170, clip=clip)
        img = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        tiles.append((rid, seq, pno, img, r))
        print('ok', rid, seq, 'p%d' % (pno + 1), img.size)
    if not tiles:
        print('无可用样本')
        return
    W = 1500
    rows = []
    for rid, seq, pno, img, r in tiles:
        h = int(img.height * W / img.width)
        rows.append(img.resize((W, h)))
    gap = 14
    H = sum(t.height for t in rows) + gap * (len(rows) + 1) + 30 * len(rows)
    canvas = Image.new('RGB', (W + 20, H), 'white')
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FONT, 22)
    y = gap
    for (rid, seq, pno, img, r), t in zip(tiles, rows):
        d.rectangle([10, y - 2, W + 8, y + t.height + 30], outline=(200, 200, 200))
        d.text((16, y + 4), u'卷%d 第%d题 (p%d) sim=%s' % (rid, seq, pno + 1, r['相似度']), font=f, fill=(0, 0, 0))
        canvas.paste(t, (10, y + 30))
        y += t.height + 30 + gap
    out = os.path.join(OUT, '行切块吸附_原卷抽样核验_20261213.png')
    canvas.save(out, quality=92)
    print('->', out, canvas.size)


main()
