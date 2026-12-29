# -*- coding: utf-8 -*-
"""根号/绝对值矢量重建：对指定卷做 dry 试重建，与库内题干对照"""
import sys, os, csv, sqlite3, re
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
from _pdf_sym_rebuild import page_lines
import pymupdf

DB = os.path.join(BASE, "data", "app.db")
OUT = os.path.join(BASE, "data", "export", "根号重建_dry_20261212.csv")
CN = re.compile(u'[\u4e00-\u9fff]')
IMG = re.compile(u'【IMG:[^】]*】')


def cn(s):
    return u''.join(CN.findall(IMG.sub(u'', s or u'')))


def main():
    rids = [int(x) for x in sys.argv[1:]]
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    rows, agg = [], []
    for rid in rids:
        pdf = RK.to_pdf(rid)
        if not pdf:
            print('[%s] 无 PDF，跳过' % rid)
            continue
        doc = pymupdf.open(pdf)
        cache = {}
        n_q = n_loc = n_rb = n_good = 0
        qs = conn.execute('select id,resource_id,seq,stem,options,answer,pickable from questions '
                          'where resource_id=? and id in (select qid from _sqrt_lost_out_bak) '
                          'order by seq', (rid,)).fetchall()
        for q in qs:
            d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4],
                     answer=q[5], pickable=q[6])
            n_q += 1
            box = RK.locate_box(d)
            if not box:
                rows.append([rid, d['id'], d['seq'], '', 0, 0, 0, '', d['stem'], ''])
                continue
            n_loc += 1
            pno = box['page'] - 1
            if pno not in cache:
                cache[pno] = page_lines(pdf, pno, doc)
            y0, y1 = box['rect'][1], box['rect'][3]
            seq = d['seq']
            seg = None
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
                rows.append([rid, d['id'], d['seq'], box['page'], o_sq, 0, 0.0,
                             d['pickable'], o, u'[题号未命中，未重建]'])
                continue
            rb = u' '.join(t for cy, t in cache[pno] if seg[0] <= cy <= seg[1])
            o = d['stem'] or u''
            o_sq, r_sq = o.count(u'√'), rb.count(u'√')
            oc, rc = cn(o), cn(rb)
            cov = 0.0
            if oc:
                hit = sum(1 for ch in set(oc) if ch in rc)
                # 用逐字重叠加权
                from collections import Counter
                A, B = Counter(oc), Counter(rc)
                cov = sum(min(A[k], B[k]) for k in A) / float(len(oc))
            if r_sq:
                n_rb += 1
                if cov >= 0.7 and r_sq >= 1:
                    n_good += 1
            rows.append([rid, d['id'], d['seq'], box['page'], o_sq, r_sq, round(cov, 3),
                         d['pickable'], o, rb])
        agg.append([rid, n_q, n_loc, n_rb, n_good])
        print('[%s] 题 %d / 定位 %d / 重建出√ %d / 高置信 %d' % (rid, n_q, n_loc, n_rb, n_good))
        doc.close()
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', 'seq', 'page', '原库√数', '重建√数', '汉字覆盖', 'pickable', '原库题干', '重建题干'])
        w.writerows(rows)
    print('-> %s (%d 行)' % (OUT, len(rows)))
    tot_q = sum(a[1] for a in agg); tot_rb = sum(a[3] for a in agg); tot_g = sum(a[4] for a in agg)
    print('合计：题 %d / 重建出√ %d / 高置信 %d' % (tot_q, tot_rb, tot_g))


if __name__ == "__main__":
    main()
