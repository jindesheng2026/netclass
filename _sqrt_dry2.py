# -*- coding: utf-8 -*-
"""v5 dry（分式-根号耦合）：3 卷同一批题，与 v4 结果并列输出"""
import sys, os, csv, sqlite3, re
from collections import Counter
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
from _sym_rebuild2 import page_lines2
import pymupdf

DB = os.path.join(BASE, "data", "app.db")
OUT = os.path.join(BASE, "data", "export", "根号重建v5_分式耦合_dry_20261212.csv")
CN = re.compile(u'[\u4e00-\u9fff]')
IMG = re.compile(u'【IMG:[^】]*】')


def cn(s):
    return u''.join(CN.findall(IMG.sub(u'', s or u'')))


def main():
    rids = [int(x) for x in sys.argv[1:]]
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    old = {}
    try:
        for r in csv.DictReader(open(os.path.join(BASE, 'data', 'export', '根号重建_dry_20261212.csv'), encoding='utf-8-sig')):
            old[r['qid']] = r['重建题干']
    except Exception:
        pass
    rows = []
    agg = []
    for rid in rids:
        pdf = RK.to_pdf(rid)
        doc = pymupdf.open(pdf)
        cache = {}
        n_q = n_loc = n_rb = n_good = n_frac = 0
        qs = conn.execute('select id,resource_id,seq,stem,options,answer,pickable from questions '
                          'where resource_id=? and id in (select qid from _sqrt_lost_out_bak) '
                          'order by seq', (rid,)).fetchall()
        for q in qs:
            d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], answer=q[5], pickable=q[6])
            n_q += 1
            box = RK.locate_box(d)
            if not box:
                continue
            n_loc += 1
            pno = box['page'] - 1
            if pno not in cache:
                cache[pno] = page_lines2(pdf, pno, doc)
            y0, y1 = box['rect'][1], box['rect'][3]
            seg = None
            seq = d['seq']
            if seq:
                starts = []
                for cy, t in cache[pno]:
                    m = re.match(u'^(\\d{1,3})[．.、]', (t or u'').strip())
                    if m:
                        starts.append((int(m.group(1)), cy))
                hit = [cy for n, cy in starts if n == seq]
                if hit:
                    a = hit[0] - 5
                    nxt = [cy for n, cy in starts if cy > a + 2]
                    b = (min(nxt) - 5) if nxt else (y1 + 4)
                    seg = (a, min(max(b, a + 10), y1 + 4))
            if not seg:
                continue
            rb = u' '.join(t for cy, t in cache[pno] if seg[0] <= cy <= seg[1])
            o = d['stem'] or u''
            o_sq, r_sq = o.count(u'√'), rb.count(u'√')
            oc, rc = cn(o), cn(rb)
            cov = 0.0
            if oc:
                A, B = Counter(oc), Counter(rc)
                cov = sum(min(A[k], B[k]) for k in A) / float(len(oc))
            if r_sq:
                n_rb += 1
                if cov >= 0.7:
                    n_good += 1
            if u'(' in rb and u')/(' in rb:
                n_frac += 1
            rows.append([rid, d['id'], d['seq'], box['page'], o_sq, r_sq, round(cov, 3),
                         u'Y' if (cov >= 0.7 and r_sq) else u'',
                         u'Y' if (u')/(' in rb) else u'',
                         old.get(str(d['id']), u''), rb, o])
        agg.append([rid, n_q, n_loc, n_rb, n_good, n_frac])
        print('[%s] 题 %d / 定位 %d / 出√ %d / 高置信 %d / 分式结构 %d' % (rid, n_q, n_loc, n_rb, n_good, n_frac))
        doc.close()
    def clean(s):
        return u''.join(ch for ch in (s or u'') if not (0xD800 <= ord(ch) <= 0xDFFF))
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', 'seq', 'page', '原库√数', 'v5√数', '汉字覆盖', '高置信', '有分式结构', 'v4重建', 'v5重建', '原库题干'])
        for r in rows:
            w.writerow([clean(x) if isinstance(x, str) else x for x in r])
    print('-> %s (%d 行)' % (OUT, len(rows)))
    print('合计：题 %d / 出√ %d / 高置信 %d / 含分式结构 %d' % (
        sum(a[1] for a in agg), sum(a[3] for a in agg), sum(a[4] for a in agg), sum(a[5] for a in agg)))


if __name__ == '__main__':
    main()
