# -*- coding: utf-8 -*-
"""跨页串图：stem 内联的 IMG 实际属于上一题（跨页边界图被重复分配）
用法：python _imgcross.py [--apply]
"""
import os, re, sys, csv, sqlite3, time

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\跨页串图清单_20261212.csv"
IMG = re.compile(u'【IMG:(p(\\d+)_x(\\d+)_[\\d_]+(?:\\.png|\\.jpg))】')


def main():
    apply = '--apply' in sys.argv
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=300000')
    rids = [r[0] for r in conn.execute(
        "select distinct resource_id from questions where instr(stem,'【IMG:')>0").fetchall()]
    print('含内联 IMG 的卷', len(rids))
    rows = []
    t0 = time.time()
    for k, rid in enumerate(rids):
        qs = conn.execute("select id,seq,stem,images from questions where resource_id=? order by seq",
                          (rid,)).fetchall()
        by_seq = {}
        for q in qs:
            by_seq.setdefault(q[1], []).append(q)
        for q in qs:
            qid, seq, stem, imgs = q
            ms = IMG.findall(stem or u'')
            if not ms:
                continue
            prevs = [by_seq[s] for s in (seq - 1, seq - 2) if s in by_seq]
            for m in ms:
                f = m[0]
                for pv in prevs:
                    for pq in pv:
                        if f in (pq[2] or u'') or f in (pq[3] or u''):
                            rows.append([rid, qid, seq, f, pq[1], pq[0], stem or u'', imgs or u''])
                            break
                    else:
                        continue
                    break
        if (k + 1) % 200 == 0:
            print('  %d/%d 卷, 命中 %d, %.0fs' % (k + 1, len(rids), len(rows), time.time() - t0), flush=True)
    # 去重（同一 qid+img 只留一条）
    seen, ded = set(), []
    for r in rows:
        key = (r[1], r[3])
        if key in seen:
            continue
        seen.add(key)
        ded.append(r)
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp)
        w.writerow(['rid', 'qid', 'seq', '串进来的图', '上题seq', '上题qid', '题干', 'images'])
        w.writerows(ded)
    print('命中 %d 条（去重后）-> %s' % (len(ded), OUT))
    if not apply:
        print('dry 完成，未写库')
        return
    conn.execute("create table if not exists _img_cross_bak(qid integer primary key, rid integer,"
                 " img text, stem_old text, images_old text, tag text)")
    n = 0
    for rid, qid, seq, f, pseq, pqid, stem, imgs in ded:
        ns = (stem or u'').replace(u'【IMG:%s】' % f, u'')
        lst = [x for x in re.findall(u'p\\d+_x\\d_[\\d_]+\\.(?:png|jpg)', imgs or u'') if x != f]
        ni = u'[' + u', '.join('"%s"' % x for x in lst) + u']' if lst else u'[]'
        conn.execute("insert or replace into _img_cross_bak(qid,rid,img,stem_old,images_old,tag)"
                     " values(?,?,?,?,?,?)", (qid, rid, f, stem, imgs, 'cross'))
        conn.execute("update questions set stem=?, images=? where id=?", (ns, ni, qid))
        n += 1
    conn.commit()
    print('已摘 %d 条，备份 _img_cross_bak' % n)


if __name__ == '__main__':
    main()
