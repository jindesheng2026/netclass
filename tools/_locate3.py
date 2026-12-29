# -*- coding: utf-8 -*-
"""定位三类问题：答案待补 1447 / 双空格 249"""
import sys, os, sqlite3, json
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db")
c.row_factory = sqlite3.Row


def q(sql, *a):
    return [dict(r) for r in c.execute(sql, a)]


print("== cond_reason 取值 Top20 ==")
for r in q("""select cond_reason, count(*) n from questions
              where cond_reason is not null and cond_reason<>'' group by cond_reason order by n desc limit 20"""):
    print("  %-40s %d" % (r["cond_reason"][:40], r["n"]))

print("\n== 全库双空格题 ==")
print("  stem含双空格", q("select count(*) n from questions where stem like '%  %'")[0]["n"])
print("  answer含双空格", q("select count(*) n from questions where answer like '%  %'")[0]["n"])
print("  任一", q("select count(*) n from questions where stem like '%  %' or answer like '%  %'")[0]["n"])
print("  stem双空格 且 pickable=1", q("select count(*) n from questions where stem like '%  %' and pickable=1")[0]["n"])

print("\n== 已解析但缺答案（有题目无答案）的卷 ==")
for r in q("""select r.ext, count(distinct r.id) vols, count(*) nq from questions qm
              join resources r on qm.resource_id=r.id
              where qm.has_answer=0 and r.parse_status='parsed'
              group by r.ext order by vols desc"""):
    print("  %-6s 卷%-5d 题%d" % (r["ext"], r["vols"], r["nq"]))
