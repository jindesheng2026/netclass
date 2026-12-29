# -*- coding: utf-8 -*-
"""在 276 条出池题上 dry 验证「符号在位」判据"""
import os, sys, csv, sqlite3, re, random
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import review_kit as RK
import symcheck, pymupdf

DB = os.path.join(BASE, "data", "app.db")
OUT = os.path.join(BASE, "data", "export", "符号在位判据_dry_20261212.csv")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    rows = conn.execute('select qid,rid,seq from _sqrt_lost_out_bak').fetchall()
    random.seed(7)
    picked = sorted(random.sample(rows, min(n, len(rows))), key=lambda r: r[1])
    out, cache = [], {}
    stat = dict(lost=0, suspect=0, ok=0, noloc=0)
    doc = None
    cur = None
    for qid, rid, seq in picked:
        if rid != cur:
            if doc:
                doc.close()
            pdf = RK.to_pdf(rid)
            doc = pymupdf.open(pdf) if pdf else None
            cur = rid
        if not doc:
            out.append([rid, qid, seq, 'no_pdf', '', 0, 0]); stat['noloc'] += 1; continue
        q = conn.execute('select id,resource_id,seq,stem,options,answer from questions where id=?', (qid,)).fetchone()
        if not q:
            continue
        d = dict(id=q[0], resource_id=q[1], seq=q[2], stem=q[3], options=q[4], answer=q[5])
        box = RK.locate_box(d)
        if not box:
            out.append([rid, qid, seq, 'noloc', '', 0, 0]); stat['noloc'] += 1; continue
        pno = box['page'] - 1
        pg = doc[pno]
        # 题号切块
        y0, y1 = box['rect'][1], box['rect'][3]
        lines = pg.get_text('dict')['blocks']
        starts = []
        for blk in lines:
            if blk.get('type') != 0:
                continue
            for ln in blk['lines']:
                t = u''.join(sp['text'] for sp in ln['spans']).strip()
                m = re.match(u'^(\\d{1,3})[．.、]', t)
                if m:
                    starts.append((int(m.group(1)), (ln['bbox'][1] + ln['bbox'][3]) / 2))
        hit = [cy for k, cy in starts if k == seq]
        if hit:
            a = hit[0] - 5
            nxt = [cy for k, cy in starts if cy > a + 2]
            b = (min(nxt) - 5) if nxt else y1 + 4
            y0, y1 = a, min(max(b, a + 10), y1 + 4)
        st, detail = symcheck.judge(pg, y0, y1, d['stem'])
        stat[st] += 1
        out.append([rid, qid, seq, st, detail, round(y0), round(y1)])
    if doc:
        doc.close()
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'qid', 'seq', '判据', '说明', 'y0', 'y1'])
        w.writerows(out)
    print('抽样 %d 题：' % len(out), stat)
    print('->', OUT)


if __name__ == '__main__':
    main()
