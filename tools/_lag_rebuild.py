# -*- coding: utf-8 -*-
"""从删除备份中重建 pickable 滞后题集合，供质量评估"""
import sqlite3, json, gzip, sys, os, time
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\backup\_del_nonstem_20261206.jsonl.gz"

con = sqlite3.connect(DB)
con.isolation_level = None

# 1. 建临时表导入备份
con.execute("DROP TABLE IF EXISTS _lag_bak")
con.execute("""CREATE TABLE _lag_bak(
 id INTEGER PRIMARY KEY, resource_id INTEGER, seq INTEGER, qtype TEXT, stem TEXT,
 options TEXT, answer TEXT, analysis TEXT, points TEXT, score REAL, difficulty TEXT,
 images TEXT, has_answer INTEGER, opts_bad INTEGER, cond_bad INTEGER, cond_reason TEXT,
 pickable INTEGER, kp TEXT)""")
t = time.time(); n = 0
rows = []
with gzip.open(BAK, 'rt', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        rows.append(tuple(d.get(c) for c in
            ('id','resource_id','seq','qtype','stem','options','answer','analysis','points',
             'score','difficulty','images','has_answer','opts_bad','cond_bad','cond_reason','pickable','kp')))
        n += 1
con.execute("BEGIN")
con.executemany("INSERT INTO _lag_bak VALUES(%s)" % ','.join(['?']*18), rows)
con.execute("COMMIT")
print("导入备份 %d 条 %.0fs" % (n, time.time()-t))

NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(trim(r.dup_of),'')=''
  and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
  and coalesce(trim(r.stage),'') in ('小学','初中')
  and not exists (select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""" % NON

J = "from _lag_bak q join resources r on r.id=q.resource_id where "
n1, = con.execute("select count(*) " + J + base).fetchone()
n2, = con.execute("select count(*) " + J + base + " and (" + COND + ")").fetchone()
print("\n卷在库、判据前过关但 pickable=0：%d" % n1)
print("按现行规则应当可组卷：%d" % n2)

# 卷已被删（捞不回的）
n3, = con.execute("select count(*) from _lag_bak q where q.pickable=0 and not exists(select 1 from resources r where r.id=q.resource_id)").fetchone()
print("pickable=0 且所在卷资源已删（需连卷一起恢复）：%d" % n3)

print("\n--- 滞后题按学科")
for r in con.execute("select r.subject, count(*) n " + J + base + " and (" + COND + ") group by r.subject order by n desc"):
    print("   %-8s %6d" % (r[0], r[1]))

print("\n--- 滞后题按学段")
for r in con.execute("select r.stage, count(*) n " + J + base + " and (" + COND + ") group by r.stage"):
    print("   %-8s %6d" % (r[0], r[1]))

print("\n--- 滞后题按卷数")
n卷, = con.execute("select count(distinct r.id) " + J + base + " and (" + COND + ")").fetchone()
print("   %d 卷" % n卷)

# 质量字段概览
print("\n--- 质量字段")
q = """select
 sum(case when coalesce(has_answer,0)=1 then 1 else 0 end),
 sum(case when coalesce(opts_bad,0)=1 then 1 else 0 end),
 sum(case when coalesce(cond_bad,0)=1 then 1 else 0 end),
 sum(case when q.images is not null and q.images not in ('','[]') then 1 else 0 end),
 sum(case when length(trim(coalesce(q.stem,'')))<15 then 1 else 0 end),
 sum(case when coalesce(trim(q.answer),'')='' then 1 else 0 end),
 count(*)
 """ + J + base + " and (" + COND + ")"
ha, ob, cb, im, sh, noa, tot = con.execute(q).fetchone()
print("   有答案标记 %d / 选项坏 %d / 判废 %d / 带图 %d / 题干<15字 %d / 答案为空 %d   共 %d" % (ha, ob, cb, im, sh, noa, tot))

print("\n--- 按题型")
for r in con.execute("select q.qtype, count(*) n " + J + base + " and (" + COND + ") group by q.qtype order by n desc"):
    print("   %-8s %6d" % (r[0], r[1]))
con.close()
