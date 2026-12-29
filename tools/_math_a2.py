# -*- coding: utf-8 -*-
"""数学题专项分析 —— 第二层：不可组卷成因（互斥分档）与题级缺陷"""
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row

# 先把数学题塞进临时表，避免反复 join
con.isolation_level = None
con.execute("DROP TABLE IF EXISTS _m")
con.execute("""CREATE TEMP TABLE _m AS
 select q.id, q.resource_id, q.qtype, q.stem, q.options, q.answer, q.images,
        q.pickable, q.has_answer, q.opts_bad, q.cond_bad, q.cond_reason,
        r.stage, r.grade, r.category, r.edition, r.dup_of, r.internal_only,
        (select count(*) from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1) blk
 from questions q join resources r on r.id=q.resource_id where r.subject='数学'""")
print("装载数学题 %d" % con.execute("select count(*) from _m").fetchone()[0])

# 互斥分档（不可组卷）
COND = pick_rules.cond('q', 'r.subject').replace('q.', 'q.').replace('r.', 'r.')
# 需要真实表别名，改为对 questions/resources 直接算
def one(sql):
    return con.execute(sql).fetchone()[0]

BASE = "from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=0"
tot0 = one("select count(*) " + BASE)
print("pickable=0 的数学题 %d" % tot0)

cats = [
 ("重复卷（dup_of 非空）", "coalesce(trim(r.dup_of),'')<>''"),
 ("内部资料（internal_only）", "coalesce(r.internal_only,0)=1"),
 ("教辅类（category=教辅）", "coalesce(r.category,'')='教辅'"),
 ("学段高中", "coalesce(trim(r.stage),'') not in ('小学','初中') and coalesce(trim(r.stage),'')<>''"),
 ("学段为空", "coalesce(trim(r.stage),'')=''"),
 ("卷级屏蔽 pool_block", "exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)"),
]
used = set(); rowsout = []
remaining = "1=1"
for name, cond in cats:
    n = one("select count(*) " + BASE + " and not (%s) and (%s)" % (remaining, cond))
    rowsout.append((name, n))
    remaining += " and not (%s)" % cond
# 剩余：资源层全过，题级判据不过
rest = one("select count(*) " + BASE + " and not (%s)" % remaining)
rowsout.append(("资源层全过、题级判据不过", rest))

print("\n--- 不可组卷成因（互斥）")
for name, n in rowsout:
    print("   %-26s %8d  %5.1f%%" % (name, n, 100.0*n/tot0))
print("   %-26s %8d" % ("合计", sum(x[1] for x in rowsout)))

# 题级判据不过的细分
SUB = BASE + " and not (%s)" % remaining
print("\n--- 「题级判据不过」细分（%d 题）" % rest)
subs = [
 ("cond_bad=1（已判废）", "coalesce(q.cond_bad,0)=1"),
 ("有 cond_reason 但未置 cond_bad", "coalesce(trim(q.cond_reason),'')<>'' and coalesce(q.cond_bad,0)=0"),
 ("选择题选项<3", "q.qtype in ('choice','multi') and (q.options is null or q.options in ('','[]'))"),
 ("题干为空或<8字", "length(trim(coalesce(q.stem,'')))<8"),
 ("题干占位「题干缺失」", "q.stem like '%题干缺失%'"),
 ("题干超长(>1200字)", "length(coalesce(q.stem,''))>1200"),
 ("stem 含解析/答案文本", "(q.stem like '%【解析】%' or q.stem like '%考点：%' or q.stem like '%故选%')"),
 ("选择题答案非字母", "q.qtype='choice' and coalesce(trim(q.answer),'')<>'' and trim(q.answer) not glob '[A-Da-d]'"),
]
us2 = set(); rem2 = "1=1"
for name, cond in subs:
    n = one("select count(*) " + SUB + " and not (%s) and (%s)" % (rem2, cond))
    print("   %-28s %8d" % (name, n))
    rem2 += " and not (%s)" % cond
n = one("select count(*) " + SUB + " and not (%s)" % rem2)
print("   %-28s %8d" % ("其余（pickable 未回填等）", n))
con.close()
