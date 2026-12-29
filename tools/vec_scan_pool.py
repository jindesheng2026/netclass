# -*- coding: utf-8 -*-
r"""vec_scan_pool.py —— 池内 PDF 卷「公式矢量化」检测（补 pool_block 之外的卷）

判据沿用 detect_vec_pdf.py：某页矢量小块多而文字少 → 公式是画出来的。
只扫池内有题、且不在 pool_block 的卷；输出清单，不写库。

用法:
  python tools\vec_scan_pool.py --limit 300        # 试跑
  python tools\vec_scan_pool.py --all              # 全量（约 11k 卷）
  python tools\vec_scan_pool.py --apply            # 把命中卷写入 pool_block(level='V')
"""
import os, sys, csv, time, sqlite3
import pymupdf

# MuPDF 对损坏 PDF 每页刷 error 到 stderr，走 PowerShell 管道会把进程拖死，必须先重定向
sys.stderr = open(os.devnull, 'w')

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data', 'export', '矢量公式卷_池内_20261205.csv')

ARGS = sys.argv[1:]
LIMIT = 0
APPLY = '--apply' in ARGS
for i, a in enumerate(ARGS):
    if a == '--limit' and i + 1 < len(ARGS):
        LIMIT = int(ARGS[i + 1])


def page_score(pg):
    chars = len((pg.get_text('text') or '').strip())
    shapes = 0
    for d in pg.get_drawings():
        r = d['rect']
        if 1.0 <= r.width * r.height <= 3000 and r.height <= 45 and r.width <= 300:
            shapes += 1
    return chars, shapes


def judge(path):
    doc = pymupdf.open(path)
    n = doc.page_count
    # 题干多在前半，前 3 页 + 中间 1 页，最多 4 页
    idx = list(range(min(3, n)))
    if n > 6:
        idx.append(n // 2)
    total_c = total_s = hot = 0
    for i in idx:
        try:
            c, s = page_score(doc[i])
        except Exception:
            continue
        total_c += c; total_s += s
        if s >= 60 and c <= 1500:
            hot += 1
    doc.close()
    share = hot / float(max(1, len(idx)))
    return {'pages': n, 'chars': total_c, 'shapes': total_s, 'hot': hot,
            'sampled': len(idx), 'share': share,
            'verdict': (share >= 0.34 and total_s >= 120)}


def main():
    c = sqlite3.connect(DB, timeout=300)
    # 注意：不能用 correlated exists(select 1 from questions where q.resource_id=r.id and q.pickable=1)，
    # SQLite 会选 idx_q_pick(pickable) 而不是 idx_q_res(resource_id)，等于每卷扫 80 万行池内题，
    # 5.7 万卷跑不完。改派生表，把池内卷一次性物化。
    rows = c.execute("""
        select r.id, r.name, r.stage, r.subject, r.question_count, r.path
        from resources r
        join (select distinct resource_id rid from questions where pickable=1) p on p.rid = r.id
        where r.ext='.pdf' and r.dup_of is null
          and not exists(select 1 from pool_block pb where pb.rid=r.id)
        order by r.id""").fetchall()
    print('候选卷 %d' % len(rows), flush=True)
    if LIMIT:
        rows = rows[:LIMIT]
        print('本次只跑前 %d 卷' % len(rows), flush=True)
    out, t0, miss = [], time.time(), 0
    for i, (rid, name, stage, subject, qn, path) in enumerate(rows, 1):
        if not path or not os.path.exists(path):
            miss += 1; continue
        try:
            j = judge(path)
        except Exception:
            miss += 1; continue
        out.append({'卷id': rid, '卷名': name, '学段': stage, '学科': subject, '题数': qn,
                    '页数': j['pages'], '抽样页': j['sampled'], '命中页': j['hot'],
                    '命中占比': round(j['share'], 2), '抽样文字': j['chars'],
                    '抽样矢量块': j['shapes'], '判定': '矢量公式卷' if j['verdict'] else ''})
        if i % 100 == 0:
            nv = sum(1 for x in out if x['判定'])
            print('  %d/%d 已判 %d 卷 用时%.0fs 命中%d' % (i, len(rows), len(out), time.time() - t0, nv), flush=True)
    hit = [x for x in out if x['判定']]
    print('\n共判 %d 卷，命中矢量公式卷 %d 卷，缺失/异常 %d 卷，用时 %.0fs' %
          (len(out), len(hit), miss, time.time() - t0))
    print('命中率 %.1f%%，单卷均速 %.2fs' % (100.0 * len(hit) / max(1, len(out)), (time.time() - t0) / max(1, len(out))))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()) if out else ['卷id'])
        w.writeheader(); w.writerows(out)
    print('清单:', OUT)
    if APPLY and hit:
        ts = time.strftime('%Y-%m-%d')
        for x in hit:
            c.execute("""INSERT OR REPLACE INTO pool_block(rid,level,reason,added,active,note)
                         VALUES(?,?,?,?,1,?)""",
                      (x['卷id'], 'V', '公式矢量化(矢量块%s 命中%s/%s页 文字%s)' %
                       (x['抽样矢量块'], x['命中页'], x['抽样页'], x['抽样文字']), ts,
                       'detect_vec 判据，重建后 active=0'))
        c.commit()
        n = c.execute("select count(*) from pool_block where level='V' and active=1").fetchone()[0]
        qn = c.execute("""select count(*) from questions q where q.pickable=1
                          and exists(select 1 from pool_block pb where pb.rid=q.resource_id and pb.active=1)""").fetchone()[0]
        print('已写入 pool_block: V 级 %d 卷；闸内合计挡池内 %d 题' % (n, qn))
    c.close()


if __name__ == '__main__':
    main()
