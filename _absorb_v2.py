# -*- coding: utf-8 -*-
"""入库后抽样核验：从 _absorb_bak 抽 N 条，导出旧/新对照 CSV，并按需渲染原卷题块。
用法: python _absorb_v2.py [n] [draw]"""
import sys, os, re, csv, difflib
sys.path.insert(0, r'E:\jin\netclass')
import db, fitz
from PIL import Image, ImageDraw, ImageFont

OUT = r'E:\jin\netclass\data\export'
FONT = r'C:\Windows\Fonts\msyh.ttc'
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')
SUB = re.compile(u'[\\u2080-\\u2089]')
SUP = re.compile(u'[\\u00b2\\u00b3\\u00b9\\u2070\\u2074-\\u2079\\u207a-\\u207f]')


def norm(t):
    return re.sub(u'[\\s\\u3000]+', '', t or '')


def sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    if len(a) < 10 or len(b) < 10:
        return 1.0 if a == b else 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def grab(n):
    with db.db() as c:
        rows = c.execute('''select b.qid, b.rid, b.stem as o, q.stem as n, q.src_seq as seq,
                                   b.answer as oa, q.answer as na, b.analysis as ox, q.analysis as nx,
                                   b.options as oo, q.options as no
                            from _absorb_bak b join questions q on q.id=b.qid''').fetchall()
    rows = [dict(x) for x in rows]
    per = {}
    out = []
    for r in rows:
        per.setdefault(r['rid'], 0)
        if per[r['rid']] >= 1:
            continue
        per[r['rid']] += 1
        out.append(r)
    out.sort(key=lambda r: sim(r['o'], r['n']))
    return out[:n] if n else out


def find_block(page, seq):
    lines = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans'])
            if t.strip():
                lines.append((l['bbox'], t))
    lines.sort(key=lambda z: z[0][1])
    for i, (bb, t) in enumerate(lines):
        m = QNO.match(t)
        if m and int(m.group(1)) == seq:
            y1 = page.rect.height * 0.97
            for bb2, t2 in lines[i + 1:]:
                if QNO.match(t2):
                    y1 = bb2[1] + 4
                    break
            return bb[1] - 6, y1
    return None


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    rows = grab(n)
    print('样本', len(rows), '涉卷', len(set(r['rid'] for r in rows)))
    ds = [r for r in rows if SUB.findall(r['n']) != SUB.findall(r['o'])]
    print('下标数变化', len(ds))
    # 统计
    chg = [r for r in rows if norm(r['o']) != norm(r['n'])]
    print('题干有实质变化', len(chg))
    p = os.path.join(OUT, '行切块吸附_入库抽样_20261213.csv')
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', 'seq', '相似度', '题干变', '答案变', '解析变', '旧题干', '新题干'])
        for r in rows:
            w.writerow([r['rid'], r['qid'], r['seq'], round(sim(r['o'], r['n']), 3),
                        'Y' if norm(r['o']) != norm(r['n']) else '',
                        'Y' if (r['oa'] or '') != (r['na'] or '') else '',
                        'Y' if (r['ox'] or '') != (r['nx'] or '') else '',
                        r['o'][:200], r['n'][:200]])
    print('->', p)
    if len(sys.argv) > 2 and sys.argv[2] == 'draw':
        draw(rows[:8], '行切块吸附_入库抽样图_20261213.png')


def draw(rows, name):
    tiles = []
    for r in rows:
        rid = int(r['rid'])
        seq = r['seq'] if isinstance(r['seq'], int) else None
        if seq is None:
            continue
        res = db.q1('select path from resources where id=?', (rid,))
        path = res['path']
        if not os.path.isabs(path):
            path = os.path.join(r'E:\jin\netclass', path)
        if not os.path.exists(path):
            continue
        doc = fitz.open(path)
        got = None
        for pno in range(min(doc.page_count, 30)):
            blk = find_block(doc[pno], seq)
            if blk:
                got = (doc[pno], blk, pno)
                break
        if not got:
            continue
        page, (y0, y1), pno = got
        clip = fitz.Rect(0, max(0, y0), page.rect.width, min(page.rect.height, y1))
        pm = page.get_pixmap(dpi=170, clip=clip)
        img = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        tiles.append((rid, seq, pno, img))
    if not tiles:
        print('无可渲染样本')
        return
    W = 1450
    gap = 14
    scaled = [t[3].resize((W, int(t[3].height * W / t[3].width))) for t in tiles]
    H = sum(s.height for s in scaled) + (gap + 30) * len(scaled) + gap
    cv = Image.new('RGB', (W + 20, H), 'white')
    d = ImageDraw.Draw(cv)
    f = ImageFont.truetype(FONT, 22)
    y = gap
    for (rid, seq, pno, _), s in zip(tiles, scaled):
        d.text((16, y), u'卷%d 第%d题 (p%d)' % (rid, seq, pno + 1), font=f, fill=(0, 0, 0))
        cv.paste(s, (10, y + 30))
        y += s.height + 30 + gap
    out = os.path.join(OUT, name)
    cv.save(out, quality=92)
    print('->', out, cv.size)


main()
