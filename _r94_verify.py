# -*- coding: utf-8 -*-
import sqlite3, json, os, re
DB=r"E:\jin\netclass\data\app.db"; MED=r"E:\jin\netclass\data\media"
IDS=["1271974","1272093","1282443","1292774","1864612","1968495","1288704","1696682"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
print("=== 回填后复核 ===")
for i in IDS:
    r=cur.execute("SELECT id,resource_id,analysis,answer,images FROM questions WHERE id=?",(i,)).fetchone()
    rid=r["resource_id"]; d=os.path.join(MED,str(rid))
    imgs=json.loads(r["images"] or "[]")
    miss=[f for f in imgs if not os.path.exists(os.path.join(d,f))]
    # 解析/答案里残留的图引用是否都在本卷目录
    refs=re.findall(r"【IMG:([^】]+)】",(r["analysis"] or "")+(r["answer"] or ""))
    refmiss=[f for f in refs if not os.path.exists(os.path.join(d,f))]
    print(f"#{r['id']} rid={rid} 解析{len(r['analysis'] or '')}字 答案图引用缺{len(refmiss)} 题干图缺{len(miss)} {refmiss if refmiss else ''}")
    print("   答案:",(r['answer'] or '')[:50])
print("\n=== 库量基准 ===")
tot=cur.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
ob=cur.execute("SELECT COUNT(*) c FROM questions WHERE opts_bad=1").fetchone()["c"]
pool=cur.execute("SELECT COUNT(*) c FROM questions WHERE has_answer=1 AND pickable=1 AND is_final=1 AND opts_bad=0").fetchone()["c"]
print("total=",tot," opts_bad=",ob," 在池=",pool)
con.close()
