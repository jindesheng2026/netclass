# -*- coding: utf-8 -*-
"""把扩样明细里的「改归属」逐条裁出上下文，画成网格供目视判断修对没修对。
用法: python _draw_assign.py [n] [seed]"""
import sys, re, json, random
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
from PIL import Image, ImageDraw
import review_kit as RK
import textkit

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
det = json.load(open(r'E:\jin\netclass\data\export\_rows_expand_det.json', encoding='utf-8'))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 7
mode = sys.argv[3] if len(sys.argv) > 3 else 'mix'
random.seed(seed)

# 分层：先无 sus 的，再带 sus 的，最后随机补
if mode == 'risky':
    clean_ = [d for d in det if ('极短' in d['sus'] or '纯数字符号' in d['sus'])]
    dirty = []
else:
    clean_ = [d for d in det if not d['sus']]
    dirty = [d for d in det if d['sus']]
pick = []
seen_rid = set()
for pool in (clean_, dirty):
    for d in random.sample(pool, len(pool)):
        if len(pick) >= N: break
        if d['rid'] in seen_rid and len(seen_rid) < 6: continue
        pick.append(d); seen_rid.add(d['rid'])
while len(pick) < N and det:
    pick.append(random.choice(det))
print('pick', len(pick))

def lines_of(page, g=None):
    out = []
    subs = [page] if not g else [
        page.crop((page.bbox[0], page.bbox[1], g, page.bbox[3])),
        page.crop((g, page.bbox[1], page.bbox[2], page.bbox[3]))]
    for col, sub in enumerate(subs):
        try:
            ls = [r for r in sub.extract_text_lines(x_tolerance=2, y_tolerance=4) if (r['text'] or '').strip()]
        except Exception:
            ls = []
        for r in ls: r['col'] = col; r['sw'] = sub.width
        out.extend(ls)
    return out

tiles = []
for d in pick:
    try:
        pdf = RK.to_pdf(d['rid'])
        with pdfplumber.open(pdf) as doc:
            page = doc.pages[d['page'] - 1]
            g = textkit._gutter_x(page, min_words=20)
            ls = sorted(lines_of(page, g), key=lambda r: (r['col'], r['top']))
            y0 = max(0, d['top'] - 80); y1 = min(page.height, d['bottom'] + 80)
            # 尽量含上下相邻题号行
            for r in ls:
                t = (r['text'] or '').strip()
                if QNO.match(t):
                    if r['top'] < d['top'] and r['top'] > d['top'] - 220: y0 = max(0, r['top'] - 10)
                    if r['top'] > d['top'] and r['top'] < d['bottom'] + 220: y1 = min(page.height, r['bottom'] + 12)
            base = page.to_image(resolution=170).original.convert('RGB')
            sc = base.width / float(page.width)
            im = base.crop((0, int(y0 * sc), base.width, int(y1 * sc))).copy()
            dr = ImageDraw.Draw(im)
            for r in ls:
                t = (r['text'] or '').strip()
                yy0 = int(r['top'] * sc) - int(y0 * sc); yy1 = int(r['bottom'] * sc) - int(y0 * sc)
                if QNO.match(t):
                    dr.rectangle([0, yy0, 40, yy0 + 22], fill=(20, 140, 70))
                    dr.text((4, yy0 + 5), 'Q' + QNO.match(t).group(1), fill=(255, 255, 255))
            yy0 = int(d['top'] * sc) - int(y0 * sc); yy1 = int(d['bottom'] * sc) - int(y0 * sc)
            dr.rectangle([int(d['x0'] * sc) - 4, yy0 - 2, int(d['x1'] * sc) + 4, max(yy1, yy0 + 6) + 2], outline=(220, 40, 40), width=2)
            # 宿主行
            for r in ls:
                if abs(r['top'] - (d['top'] - 0.5)) < 3 and (r['text'] or '').strip()[:60] == d['host']:
                    h0 = int(r['top'] * sc) - int(y0 * sc); h1 = int(r['bottom'] * sc) - int(y0 * sc)
                    dr.rectangle([int(r['x0'] * sc) - 2, h0, int(r['x1'] * sc) + 2, max(h1, h0 + 4)], outline=(40, 90, 200), width=2)
            hdr = Image.new('RGB', (im.width, 34), (250, 250, 252))
            hd = ImageDraw.Draw(hdr)
            tag = '卷%d p%d  [%s]  原→题%s  新→题%s  %s' % (d['rid'], d['page'], d['text'], d['q_old'], d['q_new'], d['sus'] or '')
            hd.text((6, 4), tag[:120], fill=(180, 30, 30) if d['sus'] else (30, 30, 30))
            hd.text((6, 18), ('宿主: ' + d['host'])[:120], fill=(40, 80, 160))
            tile = Image.new('RGB', (im.width, im.height + 38), (255, 255, 255))
            tile.paste(hdr, (0, 0)); tile.paste(im, (0, 38))
            tiles.append(tile)
    except Exception as e:
        print('fail', d['rid'], d['page'], e)

cols = 2; per = 6
tw = max(t.width for t in tiles)
for si in range(0, len(tiles), per):
    chunk = tiles[si:si + per]
    rows = (len(chunk) + cols - 1) // cols
    hh = sum(max(t.height for t in chunk) for _ in range(rows)) + 34 * rows
    out = Image.new('RGB', (tw * cols + 30 * (cols - 1), hh), (235, 238, 242))
    for i, t in enumerate(chunk):
        cx = (i % cols) * (tw + 30); cy = (i // cols) * (max(x.height for x in chunk) + 34)
        out.paste(t, (cx, cy))
        ImageDraw.Draw(out).text((cx + 4, cy + t.height + 4), '#%d' % (si + i + 1), fill=(60, 60, 60))
    p = r'E:\jin\netclass\data\export\行切块吸附_改归属目视_%s_第%d张.png' % (mode, si // per + 1)
    out.save(p, quality=88)
    print('saved', p, out.size)


