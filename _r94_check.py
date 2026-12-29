# -*- coding: utf-8 -*-
import sqlite3, json, os, re
DB=r"E:\jin\netclass\data\app.db"
ids="""1680999 1696682 1721028 2184979 1895507 1252759 1953306 1965198 1948807
1277581 1786097 2109015 1968281 1942530 1949183 1953034 1271974 1272093
1282443 1945589 1292774 1562612 1956824 1291840 1283556 2132125 2259557
2105244 1846805 1864612 2110349 2108356 1967995 2129341 1968495 2127097
1749805 1702090 1928054 1893279 1887538 1288704 1293744 1955370""".split()
done={"1924192","1896569","1839234","2112066","1876826","2259555","2259571","2147359","1869262","2259493","1838921"}
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
def clip(x,n=46):
    if x is None: return ""
    x=str(x).replace("\n"," ").strip()
    return x[:n]
for i in ids:
    r=cur.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,has_answer,opts_bad,txt_bad,pickable,is_final FROM questions WHERE id=?",(i,)).fetchone()
    if not r:
        print(f"#{i:>7}  [库内不存在]"); continue
    stem=r["stem"] or ""; ans=r["answer"] or ""; opt=r["options"] or ""; ana=r["analysis"] or ""
    flags=[]
    if r["opts_bad"]: flags.append("opts_bad")
    tb=str(r["txt_bad"] or "")
    if tb and tb!="0": flags.append("txt:"+tb[:12])
    if not r["has_answer"]: flags.append("无答案")
    # 残文粗判
    if re.search(r"[Äíìîï]|【IMG:\s*$", stem+ans+ana): flags.append("残文?")
    if len(stem)<8: flags.append("题干过短")
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']:<6} ha={r['has_answer']} {' '.join(flags)}")
    print(f"    题干: {clip(stem)}")
    print(f"    答案: {clip(ans,34)} | 解析: {clip(ana,30)}")
con.close()
