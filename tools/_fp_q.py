# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("--- 下列运算正确的是 的题型/选项")
for r in con.execute("""select qtype, substr(coalesce(options,''),1,70) o, count(*) n from questions
 where stem like '下列运算正确的是%' group by qtype, o order by n desc limit 5"""):
    print("   %-7s %-70s %d" % (r[0], r[1], r[2]))
print("\n--- 涂卡说明的题型")
for r in con.execute("""select qtype, substr(coalesce(options,''),1,40) o, count(*) n from questions
 where stem like '保持卡面清洁%' group by qtype, o order by n desc limit 3"""):
    print("   %-7s %-40s %d" % (r[0], r[1], r[2]))
print("\n--- 先化简再求值 的题型")
for r in con.execute("""select qtype, count(*) n from questions where stem like '先化简， 再求值%' group by qtype"""):
    print("   %-7s %d" % (r[0], r[1]))
con.close()
