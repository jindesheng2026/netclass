# -*- coding: utf-8 -*-
import sqlite3
DB=r"E:\jin\netclass\data\app.db"
ids="""1680999 1696682 1721028 2184979 1895507 1252759 1953306 1965198 1948807
1277581 1786097 2109015 1968281 1942530 1949183 1953034 1271974 1272093
1282443 1945589 1292774 1562612 1956824 1291840 1283556 2132125 2259557
2105244 1846805 1864612 2110349 2108356 1967995 2129341 1968495 2127097
1749805 1702090 1928054 1893279 1887538 1288704 1293744 1955370""".split()
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
print("=== 标记为坏 / 出池的题 ===")
bad=[]
for i in ids:
    r=cur.execute("""SELECT id,opts_bad,cond_bad,txt_bad,pickable,is_final,has_answer,sub FROM questions WHERE id=?""",(i,)).fetchone()
    if not r: continue
    tb=str(r["txt_bad"] or "")
    flagged = (r["opts_bad"] or r["cond_bad"] or (tb and tb!="0") or not r["pickable"])
    if flagged:
        bad.append(i)
        print(f"#{r['id']} opts={r['opts_bad']} cond={r['cond_bad']} txt='{tb[:20]}' pick={r['pickable']} final={r['is_final']} ha={r['has_answer']}")
print("\n标记坏/出池数量:",len(bad))
print(bad)
# 全库当前坏题总览
print("\n=== 全库标记总览 ===")
for col in ["opts_bad","cond_bad"]:
    n=cur.execute(f"SELECT COUNT(*) c FROM questions WHERE {col}=1").fetchone()["c"]
    print(col,"=",n)
n=cur.execute("SELECT COUNT(*) c FROM questions WHERE txt_bad IS NOT NULL AND txt_bad!='' AND txt_bad!='0'").fetchone()["c"]
print("txt_bad 非空 =",n)
con.close()
