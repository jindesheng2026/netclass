# -*- coding: utf-8 -*-
import sqlite3, sys
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
NON = "('语文','英语','道法','生物','历史','地理','科学','')"
COND = pick_rules.cond('q', 'r.subject')
base = """
  coalesce(r.subject,'') in %s and q.pickable=0
  and coalesce(trim(r.subject),'')<>'' and coalesce(r.internal_only,0)=0
  and coalesce(r.category,'')<>'教辅' and coalesce(trim(r.dup_of),'')=''
""" % NON
n_c0, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s" % base).fetchone()
print("pickable=0 且无资源级原因：%d 题" % n_c0)
# 其中按当前 cond 重新判定应为 pickable=1 的
n_ok, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and (%s)" % (base, COND)).fetchone()
print("**按当前规则应可组卷（pickable 过期）：%d 题**" % n_ok)
# 占位题干
n_ph, = c.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and trim(q.stem)='（题干缺失，仅存答案与解析）'" % base).fetchone()
print("其中占位题干「（题干缺失，仅存答案与解析）」：%d 题" % n_ph)
# 样例：应可组卷的题
print("\n--- 样例 12 条（当前规则判定可进池，但库里 pickable=0）")
for r in c.execute("select q.id, q.resource_id, r.subject, q.qtype, substr(q.stem,1,100) s from questions q join resources r on r.id=q.resource_id where %s and (%s) limit 12" % (base, COND)):
    print("#%s 卷%s %s %s" % (r[0], r[1], r[2], r[3]))
    print("    ", repr(r[4]))
c.close()
