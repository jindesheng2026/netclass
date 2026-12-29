# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(r.internal_only,0)=0
  and coalesce(r.category,'')<>'教辅' and coalesce(trim(r.dup_of),'')=''""" % NON

print("--- 这 %d 题（应可组卷却被压成 0）的题干形态" % 15316)
PATS = [
 ('卷首答题须知-作答选择题时', "q.stem like '作答选择题时%%' or q.stem like '选择题每小题%' or q.stem like '选择题:每小题%'"),
 ('卷首答题须知-非选择题必须', "q.stem like '非选择题必须%'"),
 ('卷首答题须知-答卷前', "q.stem like '答卷前%'"),
 ('卷首答题须知-考生务必/考生须', "q.stem like '%考生务必%' or q.stem like '%考生须%'"),
 ('卷首答题须知-答题卡/2B铅笔', "q.stem like '%答题卡%' or q.stem like '%2B铅笔%'"),
 ('占位题干', "trim(q.stem)='（题干缺失，仅存答案与解析）'"),
 ('含【略】/答案略', "q.stem like '%【略】%' or q.stem like '%答案略%' or q.stem like '%图略%'"),
]
for name, p in PATS:
    n, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and (%s) and (%s)" % (base, COND, p)).fetchone()
    print("   %-26s %6d" % (name, n))

print("\n--- 未被以上任何形态覆盖的剩余")
cover = " or ".join("(%s)" % p for _, p in PATS)
n, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and (%s) and not (%s)" % (base, COND, cover)).fetchone()
print("   剩余 %d" % n)
for r in c.execute("select q.id, r.subject, substr(q.stem,1,90) from questions q join resources r on r.id=q.resource_id where %s and (%s) and not (%s) limit 10" % (base, COND, cover)):
    print("      #%s %s %r" % (r[0], r[1], r[2]))
c.close()
