# -*- coding: utf-8 -*-
import sys, os, sqlite3, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row
res = qa.close_gate(con, ledger=None, apply_=False)
drop = res["drop"]
shell = [x for x in drop if u"空壳占位" in str(x[4])]
print("空壳占位", len(shell))
empty_anl = 0; short_anl = 0; full_anl = 0; rows=[]
for x in shell:
    r=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(x[0],)).fetchone()
    a=(r["analysis"] or "").strip()
    if not a: empty_anl+=1
    elif len(a)<30: short_anl+=1
    else: full_anl+=1
    rows.append((x[0],x[1],bool(a),len(a),(r["stem"] or "")[:45].replace("\n"," "),(r["answer"] or "")[:20]))
print("解析空:",empty_anl," 解析短<30:",short_anl," 解析有解法:",full_anl)
print("\n--- 解析空抽样 ---")
n=0
for x in rows:
    if not x[2]:
        print("  #%d rid=%s 答:%s 干:%s" % (x[0],x[1],x[5],x[4])); n+=1
        if n>=15: break
con.close()
