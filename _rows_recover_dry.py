# -*- coding: utf-8 -*-
"""dry 实验：_page_rows 之后加「竖向碎片回收」，对比改造前后行结构与切题数。
不改生产代码，只在本地复刻行切分。"""
import sys, re, sqlite3, csv
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
import review_kit as RK
import textkit

HAN = re.compile(u'[\u4e00-\u9fff]')
QNO = re.compile(u'^\\s*(\\d{1,3})\\s*[．.、]')

def lines_of(page, g=None):
    """返回带 x 的行 dict 列表；双栏时按栏分别抽。"""
    out = []
    subs = [page] if not g else [
        page.crop((page.bbox[0], page.bbox[1], g, page.bbox[3])),
        page.crop((g, page.bbox[1], page.bbox[2], page.bbox[3]))]
    for col, sub in enumerate(subs):
        try:
            ls = [r for r in sub.extract_text_lines(x_tolerance=2, y_tolerance=4)
                  if (r['text'] or '').strip()]
        except Exception:
            ls = []
        for r in ls:
            r['col'] = col
            r['sw'] = sub.width
        out.extend(ls)
    return out

SUBNO = re.compile(u'^\\s*[（(]\\s*\\d{1,2}\\s*[）)]')

def recover(ls):
    """方案C（吸附）：碎片行不丢内容、不做文本拼接，只把它的 y 带到所属行，
    使其在 (col,top) 排序里紧跟那一行 —— 切题时归到正确的题，不再污染上一题。
    返回 (新行表, 吸附数, 其中改变了归属题的数量)。"""
    ls = [dict(r) for r in ls]
    srt = sorted(ls, key=lambda x: (x['col'], x['top']))

    def qget(idx):
        cur = None
        for i in range(0, idx + 1):
            m = QNO.match((srt[i]['text'] or '').strip())
            if m:
                cur = m.group(1)
        return cur

    n = 0; changed = 0
    for i, R in enumerate(srt):
        t = (R['text'] or '').strip()
        narrow = (R['x1'] - R['x0']) < 0.22 * (R.get('sw') or 600)
        if HAN.search(t) or len(t) > 14 or not narrow:
            continue
        if QNO.match(t) or SUBNO.match(t):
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
            q_old = qget(i - 1)
            q_new = qget(best[0])
            if q_old != q_new:
                changed += 1
            R['top'] = srt[best[0]]['top'] + 0.5
            R['bottom'] = srt[best[0]]['top'] + 1.0
            n += 1
    return ls, n, changed

def page_stat(ls):
    ls = sorted(ls, key=lambda r: (r['col'], r['top']))
    nq = 0
    total = 0
    cur = 0
    lens = []
    for r in ls:
        t = (r['text'] or '').strip()
        if QNO.match(t):
            if nq:
                lens.append(cur)
            nq += 1
            cur = len(t)
        else:
            cur += len(t)
    if nq:
        lens.append(cur)
    return nq, (sum(lens) / len(lens) if lens else 0.0)

def frag_and_bad(ls):
    """碎片行数 / 题号行紧贴无汉字窄行的数"""
    ls = sorted(ls, key=lambda r: (r['col'], r['top']))
    nf = 0
    nbad = 0
    for r in ls:
        t = (r['text'] or '').strip()
        if (not HAN.search(t)) and len(t) <= 14 and (r['x1'] - r['x0']) < 0.22 * (r.get('sw') or 600):
            nf += 1
    for i in range(1, len(ls)):
        a, b = ls[i - 1], ls[i]
        if a['col'] != b['col']:
            continue
        if QNO.match((a['text'] or '').strip()):
            tb = (b['text'] or '').strip()
            if (not HAN.search(tb)) and (b['x1'] - b['x0']) < 0.22 * (b.get('sw') or 600):
                nbad += 1
    return nf, nbad

# 卷：3 卷已知问题 + 前面扫到高危的若干卷
RIDS = [737982, 737941, 736586, 735929, 732603, 26537, 731638, 731661, 731611,
        733930, 731408, 17722, 739117, 737281, 54492]
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
import random
allr = [r[0] for r in conn.execute(
    "select id from resources where subject='数学' and parse_status='parsed' and question_count>0")]
random.seed(21)
RIDS = list(dict.fromkeys(RIDS + random.sample([x for x in allr if x not in RIDS], 5)))
print('卷数', len(RIDS))

rows_out = []
tot_old = dict(pg=0, frag=0, bad=0, q=0)
tot_new = dict(pg=0, frag=0, bad=0, q=0)
recovered_total = 0
changed_total = 0
for rid in RIDS:
    try:
        pdf = RK.to_pdf(rid)
    except Exception:
        continue
    try:
        with pdfplumber.open(pdf) as doc:
            for pno in range(1, len(doc.pages) + 1):
                page = doc.pages[pno - 1]
                g = textkit._gutter_x(page, min_words=20)
                ls0 = lines_of(page, g)
                if not ls0:
                    continue
                nf0, nb0 = frag_and_bad(ls0)
                q0, L0 = page_stat(ls0)
                ls1, rec, chg = recover(ls0)
                nf1, nb1 = frag_and_bad(ls1)
                q1, L1 = page_stat(ls1)
                recovered_total += rec
                changed_total += chg
                tot_old['pg'] += 1; tot_old['frag'] += nf0; tot_old['bad'] += nb0; tot_old['q'] += q0
                tot_new['pg'] += 1; tot_new['frag'] += nf1; tot_new['bad'] += nb1; tot_new['q'] += q1
                if rec or nb0:
                    rows_out.append([rid, pno, len(ls0), rec, chg, q0, q1, round(L0, 1), round(L1, 1)])
    except Exception as e:
        print('卷', rid, '失败', e)

print('页数', tot_old['pg'])
print('改造前: 碎片行 %d  题号紧贴碎片 %d  切出题 %d' % (tot_old['frag'], tot_old['bad'], tot_old['q']))
print('改造后: 碎片行 %d  题号紧贴碎片 %d  切出题 %d' % (tot_new['frag'], tot_new['bad'], tot_new['q']))
print('回收行合计', recovered_total, '其中改变了归属题', changed_total)
p = r'E:\jin\netclass\data\export\行切块回收_dry_20261212.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'page', '行数', '吸附数', '其中改归属', '原切题', '新切题', '原题干均长', '新题干均长'])
    for r in rows_out:
        w.writerow(r)
print('差异页', len(rows_out), '->', p)

