# -*- coding: utf-8 -*-
"""量化「图数 > 6」这条闸：只统计「其它规则全过、仅此一条不符」的题。"""
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules

DB = r"E:\jin\netclass\data\app.db"
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row

full = pick_rules.cond('q', 'r.subject')
PIC_EXPR = ("(length(q.stem) - length(replace(q.stem,'【IMG:',''))) / 6"
            " + (length(q.stem) - length(replace(q.stem,'【FIG:',''))) / 6 <= 6")
assert PIC_EXPR in full, "图数条件文本没对上"
nopic = full.replace(PIC_EXPR, "1=1")
NOPIC = ("(length(q.stem) - length(replace(q.stem,'【IMG:','')))/6"
         " + (length(q.stem) - length(replace(q.stem,'【FIG:','')))/6")

BASE = ("COALESCE(r.internal_only,0)=0 AND COALESCE(trim(r.dup_of),'')=''"
        " AND NOT EXISTS (SELECT 1 FROM pool_block pb WHERE pb.rid=r.id AND COALESCE(pb.active,1)=1)")

print("== 仅卡「图数>6」这一条的题，按图数分档 ==")
q = """SELECT CASE WHEN {P}<=10 THEN '7-10' WHEN {P}<=15 THEN '11-15' WHEN {P}<=20 THEN '16-20'
        WHEN {P}<=30 THEN '21-30' WHEN {P}<=50 THEN '31-50' WHEN {P}<=100 THEN '51-100'
        ELSE '>100' END b, COUNT(*) c
     FROM questions q JOIN resources r ON q.resource_id=r.id
     WHERE ({NOPIC}) AND {BASE} AND ({P})>6 GROUP BY b ORDER BY c DESC"""
tot = 0
for r in conn.execute(q.format(P=NOPIC, NOPIC=nopic, BASE=BASE)):
    print("  %-8s %6d" % (r["b"], r["c"])); tot += r["c"]
print("  合计 %d" % tot)

print()
print("== 按学科/题型 ==")
for r in conn.execute("""SELECT r.subject s, q.qtype t, COUNT(*) c FROM questions q JOIN resources r ON q.resource_id=r.id
                         WHERE (%s) AND %s AND (%s)>6 GROUP BY s,t ORDER BY c DESC LIMIT 12""" % (nopic, BASE, NOPIC)):
    print("  %-6s %-10s %6d" % (r["s"], r["t"], r["c"]))

print()
print("== 学段 ==")
for r in conn.execute("""SELECT r.stage s, COUNT(*) c FROM questions q JOIN resources r ON q.resource_id=r.id
                         WHERE (%s) AND %s AND (%s)>6 GROUP BY s ORDER BY c DESC""" % (nopic, BASE, NOPIC)):
    print("  %-6s %6d" % (r["s"], r["c"]))

print()
print("== 这些题里有多少是「有答案」 ==")
for r in conn.execute("""SELECT COALESCE(q.has_answer,0) ha, COUNT(*) c FROM questions q JOIN resources r ON q.resource_id=r.id
                         WHERE (%s) AND %s AND (%s)>6 GROUP BY ha""" % (nopic, BASE, NOPIC)):
    print("  has_answer=%s  %d" % (r["ha"], r["c"]))
