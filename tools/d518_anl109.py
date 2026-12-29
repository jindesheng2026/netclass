# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, hashlib
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
qid=1930109
r=con.execute("SELECT q.*,res.path,res.name,res.parse_status,res.answer_count FROM questions q LEFT JOIN resources res ON res.id=q.resource_id WHERE q.id=?",(qid,)).fetchone()
print("path:",r["path"])
print("name:",r["name"]," status:",r["parse_status"]," ans:",r["answer_count"])
an=nz(r["analysis"])
print("解析长度:",len(an))
# 小问解答出现次数
for tag in ["(1)解","（1）解","(2)解","（2）解","(3)解","（3）解","（1）根据","(1)根据"]:
    print("  出现",tag,":",an.count(tag))
print("\n===== 完整解析 =====")
print(an)
con.close()
