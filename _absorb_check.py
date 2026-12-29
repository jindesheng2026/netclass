# -*- coding: utf-8 -*-
"""对比同一批命中页：dry 判据（无行高）vs 生产 _absorb_rows（含行高 0.65 判据），
各吸附多少条。只读 PDF。"""
import sys, re, json, csv
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
import review_kit as RK
import textkit

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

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
        for r in ls:
            r['col'] = col; r['sw'] = sub.width
        out.extend(ls)
    return out

def dry_count(ls):
    ls = [dict(r) for r in ls]
    srt = sorted(ls, key=lambda z: (z['col'], z['top']))
    def qget(i):
        cur = None
        for k in range(0, i + 1):
            m = QNO.match((srt[k]['text'] or '').strip())
            if m:
                cur = m.group(1)
        return cur
    n = chg = 0
    for i, R in enumerate(srt):
        t = (R['text'] or '').strip()
        if HAN.search(t) or len(t) > 14:
            continue
        if (R['x1'] - R['x0']) >= 0.22 * (R.get('sw') or 600):
            continue
        if QNO.match(t):
            continue
        best = None
        for j, P in enumerate(srt):
            if P is R or P['col'] != R['col']:
                continue
            ov = min(R['bottom'], P['bottom']) - max(R['top'], P['top'])
            if ov <= 1.5:
                continue
            if not (R['x0'] >= P['x0'] - 3 and R['x1'] <= P['x1'] + 3):
                continue
            if best is None or ov > best[1]:
                best = (j, ov)
        if best:
            if qget(i - 1) != qget(best[0]):
                chg += 1
            n += 1
            R['top'] = srt[best[0]]['top'] + 0.5
            R['bottom'] = srt[best[0]]['top'] + 1.0
    return n, chg

det = json.load(open(r'E:\jin\netclass\data\export\_rows_expand_det.json', encoding='utf-8'))
pages = sorted(set((d['rid'], d['page']) for d in det))
print('命中页', len(pages))
rows = []
t_dry = t_dchg = t_prod = t_prodchg = 0
cache = {}
for rid, pno in pages:
    try:
        if rid not in cache:
            cache[rid] = RK.to_pdf(rid)
        with pdfplumber.open(cache[rid]) as doc:
            page = doc.pages[pno - 1]
            g = textkit._gutter_x(page, min_words=20)
            ls = lines_of(page, g)
            if not ls:
                continue
            nd, cd = dry_count(ls)
            rs = [{'t': (r['text'] or '').strip(), 'top': r['top'], 'bot': r['bottom'], 'col': r['col'],
                   'x0': r['x0'], 'x1': r['x1'], 'sw': r.get('sw') or page.width} for r in ls]
            out = textkit._absorb_rows(rs)
            np_ = sum(1 for a, b in zip(out, [[r['text'].strip(), r['top'], r['bottom'], r['col']] for r in ls])
                      if abs(a[1] - b[1]) > 1e-6)
            # 生产版改归属：被吸附行的新题号 vs 原题号
            srt0, q0 = None, None
            t_dry += nd; t_dchg += cd; t_prod += np_
            rows.append([rid, pno, nd, cd, np_])
    except Exception as e:
        print('页失败', rid, pno, e)
print('dry 吸附 %d  改归属 %d' % (t_dry, t_dchg))
print('生产 吸附 %d' % t_prod)
p = r'E:\jin\netclass\data\export\行切块吸附_生产vsdry_20261213.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'page', 'dry吸附', 'dry改归属', '生产吸附'])
    w.writerows(rows)
print('->', p)
