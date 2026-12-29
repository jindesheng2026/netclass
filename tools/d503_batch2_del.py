# -*- coding: utf-8 -*-
"""D503 批2 补删 17 道（stem_long 保留集复核出的串题/占位/教研/错配）。--dry | --apply"""
import sqlite3, csv, os, sys, datetime, collections
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
REL = {"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
       "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
       "golden_truth":"qid","answers":"question_id"}
fp = os.path.join(EXP, "_d503_批2补删台账_20261217.csv")
rows=list(csv.DictReader(open(fp,encoding='utf-8-sig')))
ids=[int(r['题ID']) for r in rows]; feat={int(r['题ID']):r['特征'] for r in rows}
print('待删',len(ids))
alive=gb=ab=0
for i in ids:
    d=con.execute("SELECT id,pickable FROM questions WHERE id=?",(i,)).fetchone()
    if not d: continue
    alive+=1
    gb+=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(i,)).fetchone()[0]
    ab+=con.execute("SELECT count(*) FROM answers WHERE question_id=?",(i,)).fetchone()[0]
print('现存',alive,'golden',gb,'answers',ab)
if gb or ab: print('中止护栏'); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"_d503_批2补删备份_{stamp}.csv")
with open(bak,'w',newline='',encoding='utf-8-sig') as w:
    cw=csv.writer(w); cw.writerow(['qid','rid','feat','qtype','has_answer','stem','options','answer','analysis','images'])
    for q in ids:
        d=con.execute("SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
        if d: cw.writerow([d[0],d[1],feat[q],d[2],d[3],(d[4] or '').replace('\n',' '),(d[5] or '').replace('\n',' '),(d[6] or '').replace('\n',' '),(d[7] or '').replace('\n',' '),d[8] or ''])
print('备份',bak)
if not APPLY: print('DRY'); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d503_del_bak(qid INTEGER,rid INTEGER,feat TEXT,qtype TEXT,has_answer INTEGER,stem TEXT,options TEXT,answer TEXT,analysis TEXT,images TEXT,at TEXT)""")
for q in ids:
    d=con.execute("SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    if d: con.execute("INSERT INTO _d503_del_bak VALUES(?,?,?,?,?,?,?,?,?,?,?)",(d[0],d[1],feat[q],d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for t,col in REL.items():
    h=",".join("?" for _ in ids); con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",ids)
con.commit()
for q in ids:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                (q,rid,"D503D2","purge",f"stem_long批2补删/{feat[q]}",2,now))
con.commit()
h=",".join("?" for _ in ids); con.execute(f"DELETE FROM questions WHERE id IN ({h})",ids); con.commit()
left=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",ids).fetchone()[0]
print('残留',left)
q1=lambda s: con.execute(s).fetchone()[0]
print('剩余总题',q1("SELECT count(*) FROM questions"),'在池',q1("SELECT count(*) FROM questions WHERE pickable=1"),'有答案',q1("SELECT count(*) FROM questions WHERE has_answer=1"),'池外',q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()
