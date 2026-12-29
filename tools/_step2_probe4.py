# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
LETTER = ("trim(coalesce(q.answer,''))<>'' AND "
          "replace(replace(replace(replace(replace(upper(trim(q.answer)),'A',''),'B',''),'C',''),'D',''),'E','')=''")
HAS_OPT = ("((instr(q.stem,'A．')>0 OR instr(q.stem,'A.')>0 OR instr(q.stem,'A、')>0 OR instr(q.stem,'A:')>0)"
           " AND (instr(q.stem,'B．')>0 OR instr(q.stem,'B.')>0 OR instr(q.stem,'B、')>0 OR instr(q.stem,'B:')>0))")
BLANK = "instr(q.stem,'____')>0"
BRACKET = "(instr(q.stem,'()')>0 OR instr(q.stem,'（）')>0 OR instr(q.stem,'（ ）')>0)"
BASE = "q.qtype IN ('solve','fill','judge') AND COALESCE(q.has_answer,0)=1 AND " + LETTER
branches = {
 'judge→清空': "q.qtype='judge'",
 '有选项痕迹→改choice': "q.qtype<>'judge' AND " + HAS_OPT,
 '无选项+下划线→清空': "q.qtype<>'judge' AND NOT %s AND %s" % (HAS_OPT, BLANK),
 '无选项+无下划线→改choice': "q.qtype<>'judge' AND NOT %s AND NOT %s" % (HAS_OPT, BLANK),
}
tot = 0
for name, w in branches.items():
    n = con.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and (%s)" % (BASE, w)).fetchone()[0]
    tot += n
    print("%-26s %6d" % (name, n))
print("%-26s %6d" % ('合计', tot))
print("\n其中「无选项+无下划线→改choice」抽样 8 条：")
for r in con.execute("select q.id,r.subject s,upper(trim(q.answer)) a,substr(q.stem,1,80) st from questions q join resources r on r.id=q.resource_id where %s and (q.qtype<>'judge' AND NOT %s AND NOT %s) limit 8" % (BASE, HAS_OPT, BLANK)):
    print("  #%s %s 答案=%s ｜ %s" % (r['id'], r['s'], r['a'], r['st'].replace("\n"," ")))
print("\n「无选项+下划线→清空」抽样 8 条：")
for r in con.execute("select q.id,r.subject s,upper(trim(q.answer)) a,substr(q.stem,1,80) st from questions q join resources r on r.id=q.resource_id where %s and (q.qtype<>'judge' AND NOT %s AND %s) limit 8" % (BASE, HAS_OPT, BLANK)):
    print("  #%s %s 答案=%s ｜ %s" % (r['id'], r['s'], r['a'], r['st'].replace("\n"," ")))
con.close()
