# -*- coding: utf-8 -*-
u"""原型：局部合成分式 —— 只动分数线区域的字符，合成 (分子)/(分母) 后塞回原位"""
import sys, re, collections, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber, textkit

CJK = re.compile(u'[\\u4e00-\\u9fff]')


def frac_compose(page, dbg=False):
    chars = [c for c in page.chars if c['text'].strip()]
    if len(chars) < 12:
        return 0
    body = collections.Counter(round(c['size'], 1) for c in chars).most_common(1)[0][0]
    hys = []
    for l in page.lines:
        if abs(l['top'] - l['bottom']) < 1.5 and 0.5 < abs(l['x1'] - l['x0']) <= 80:
            hys.append([(l['top'] + l['bottom']) / 2, l['x0'], l['x1']])
    for r in page.rects:
        if r['height'] < 3 and 0.5 < r['width'] <= 80:
            hys.append([(r['top'] + r['bottom']) / 2, r['x0'], r['x1']])
    # 同 y 的短线段合并成一条分数线（MathType 常把一条分数线画成几段）
    hys.sort()
    merged = []
    for y, x0, x1 in hys:
        if merged and abs(merged[-1][0] - y) <= 0.8 and x0 - merged[-1][2] <= 4:
            merged[-1][1] = min(merged[-1][1], x0)
            merged[-1][2] = max(merged[-1][2], x1)
        else:
            merged.append([y, x0, x1])
    hys = [tuple(m) for m in merged if m[2] - m[1] >= 3]
    used = set()
    made = []
    for y, x0, x1 in hys:
        num, den = [], []
        for k, ch in enumerate(chars):
            if k in used:
                continue
            cx = (ch['x0'] + ch['x1']) / 2
            if cx < x0 - 6 or cx > x1 + 6:
                continue
            if ch['bottom'] <= y - 0.5 and ch['top'] >= y - body * 1.15:
                num.append(k)
            elif ch['top'] >= y + 0.5 and ch['bottom'] <= y + body * 1.15:
                den.append(k)
        if not num or not den:
            continue
        nt = ''.join(chars[k]['text'] for k in sorted(num, key=lambda k: chars[k]['x0']))
        dt = ''.join(chars[k]['text'] for k in sorted(den, key=lambda k: chars[k]['x0']))
        if CJK.search(nt + dt) or len(nt) > 14 or len(dt) > 14:
            continue
        if not nt.strip() or not dt.strip():
            continue
        # 分子/分母各自字号不能超过正文
        if max(chars[k]['size'] for k in num + den) > body * 1.15:
            continue
        used.update(num)
        used.update(den)
        sx = min(chars[k]['x0'] for k in num + den)
        ex = max(chars[k]['x1'] for k in num + den)
        sy = min(chars[k]['top'] for k in num + den)
        ey = max(chars[k]['bottom'] for k in num + den)
        made.append(dict(text='(%s)/(%s)' % (nt.strip(), dt.strip()), x0=sx, x1=ex, top=sy, bottom=ey,
                         y0=sy, y1=ey, doctop=sy, width=ex - sx, height=ey - sy,
                         size=body, upright=True, fontname='FRAC', adv=ex - sx))
        if dbg:
            print(u'   FRAC (%s)/(%s) x=%.1f..%.1f y=%.1f' % (nt, dt, sx, ex, y))
    # 重建 chars
    newchars = [c for k, c in enumerate(chars) if k not in used]
    newchars.extend(made)
    page.objects['char'] = newchars
    page._textmap = None
    return len(made)


c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
for rid, pno in ((739754, 1), (734502, 0), (739760, 0)):
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    print(u'=' * 60)
    print(u'卷%d %s p%d' % (rid, (r['name'] or '')[:34], pno + 1))
    with pdfplumber.open(r['path']) as pdf:
        page = pdf.pages[pno]
        textkit.script_mark_page(page)
        print(u'  合成前：')
        for l in page.extract_text_lines(x_tolerance=2, y_tolerance=4)[:9]:
            print(u'   S|', l['text'][:110])
        n = frac_compose(page, dbg=True)
        print(u'  合成 %d 个分式，之后：' % n)
        for l in page.extract_text_lines(x_tolerance=2, y_tolerance=4)[:9]:
            print(u'   F|', l['text'][:110])
