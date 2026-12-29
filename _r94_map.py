# -*- coding: utf-8 -*-
import sqlite3, re
DB=r"E:\jin\netclass\data\app.db"
# 目标题: (本卷rid, seq, 副本rid列表)
PLAN=[
 ("1271974",25037,18,[25038]),
 ("1272093",25045,7,[25046]),
 ("1282443",26588,18,[26589]),
 ("1292774",27644,18,[27645,27646]),
 ("1288704",27264,3,[27266,27267]),
]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
def clip(x,n=70):
    return (str(x or "")[:n]).replace("\n"," ")
for qid,rid,seq,brids in PLAN:
    t=cur.execute("SELECT seq,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*95)
    print(f"#{qid} 本卷 rid={rid} seq={seq}")
    print("  本卷题干:",clip(t["stem"]))
    print("  本卷答案:",clip(t["answer"]))
    for brid in brids:
        c=cur.execute("SELECT id,seq,stem,answer,analysis FROM questions WHERE resource_id=? AND seq=?",(brid,seq)).fetchone()
        if not c:
            # 退一步：同 rid 全列表按序找
            c=cur.execute("SELECT id,seq,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq LIMIT 5",(brid,)).fetchall()
            print(f"  副本 rid={brid} 无 seq={seq}; 前列:",[(x['seq'],clip(x['stem'],30)) for x in c])
            continue
        print(f"  副本 rid={brid} #{c['id']} seq={c['seq']}")
        print("    题干:",clip(c["stem"]))
        print("    答案:",clip(c["answer"]))
        print("    解析:",clip(c["analysis"],80))
con.close()
