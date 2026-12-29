# -*- coding: utf-8 -*-
"""数学题专项分析 —— 第五层：图片可用性 + 知识点覆盖"""
import sqlite3, json, os, re, sys, time, csv

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"
PRE = re.compile(r'^(?:p|g|fix_)(\d{1,7})_')
OUT = r"E:\jin\netclass\data\export\_math_img_missing_20261206.csv"

def resolve(rid, fn):
    p = os.path.join(MEDIA, str(rid), fn)
    if os.path.exists(p):
        return p
    m = PRE.match(fn)
    if m and m.group(1) != str(rid):
        p2 = os.path.join(MEDIA, m.group(1), fn)
        if os.path.exists(p2):
            return p2
    return None

t0 = time.time()
cur = con.execute("""select q.id, q.resource_id, q.images from questions q
 join resources r on r.id=q.resource_id
 where r.subject='数学' and q.images not in ('','[]')""")
tot_q = miss_q = miss_f = tot_f = 0
miss = []
for r in cur:
    tot_q += 1
    try: fns = json.loads(r['images'])
    except Exception: fns = []
    bad = [f for f in fns if resolve(r['resource_id'], f) is None]
    tot_f += len(fns)
    if bad:
        miss_q += 1; miss_f += len(bad)
        if len(miss) < 5000:
            miss.append((r['id'], r['resource_id'], ','.join(bad[:3]), len(fns), len(bad)))
print("带图题 %d，图文件 %d 个，%.1fs" % (tot_q, tot_f, time.time()-t0))
print("有缺图的题 %d（%.2f%%），缺文件 %d 个" % (miss_q, 100.0*miss_q/max(tot_q,1), miss_f))

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['qid','rid','缺失文件(前3)','图数','缺数'])
    for x in miss: w.writerow(x)
print("明细 -> %s" % OUT)

print("\n--- 知识点覆盖")
n, kp = con.execute("""select count(*), sum(case when coalesce(trim(q.kp),'')<>'' then 1 else 0 end)
 from questions q join resources r on r.id=q.resource_id where r.subject='数学'""").fetchone()
print("  有 kp 的 %d / %d（%.1f%%）" % (kp, n, 100.0*kp/n))

print("\n--- 题级 pool_block / 卷级 pool_block")
print("  数学卷被 pool_block 屏蔽：%d 卷" % con.execute(
  "select count(distinct r.id) from resources r join pool_block pb on pb.rid=r.id where r.subject='数学' and coalesce(pb.active,1)=1").fetchone()[0])
print("  这些卷下题目数：%d" % con.execute(
  """select count(*) from questions q join resources r on r.id=q.resource_id
     where r.subject='数学' and exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""").fetchone()[0])
con.close()
