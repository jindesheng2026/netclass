# -*- coding: utf-8 -*-
"""D32 R-FIX 题干已填比较符号剥离回学生版空位。用法: python D32_apply.py [--apply]"""
import sqlite3, os, sys, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
# qid: (old, new) 仅比较位；条件式符号不在替换串内
FIX={
 1730499:('x ＜ y','x  y'),
 1730500:('2020﹣2a ＜ 2020﹣2b','2020﹣2a  2020﹣2b'),
 1738384:('kb ＜ 0','kb  0'),
 1756071:('kb ＜ 0','kb  0'),
 1738390:('k ＜ 0','k  0'),
 1738918:('y1 ＞ y²','y1  y²'),
 1700119:('S甲2 ＞ S乙2','S甲2  S乙2'),
 1701999:('S甲2 ＞ S乙2','S甲2  S乙2'),
 2180546:('2﹣2 ＜ 3⁰','2﹣2  3⁰'),
}
ro=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); ro.row_factory=sqlite3.Row
plans=[]
for qid,(o,n) in FIX.items():
    q=ro.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print('NF',qid); continue
    g=ro.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(qid,)).fetchone()[0]
    a=ro.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(qid,)).fetchone()[0]
    m=ro.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(qid,)).fetchone()[0]
    if qid in EX or g or a or m: print('护栏跳过',qid,g,a,m); continue
    stem=q['stem'] or ''
    cnt=stem.count(o)
    if cnt!=1:
        print('!! #%d 比较位命中 %d 次，跳过: %s'%(qid,cnt,repr(stem[:80]))); continue
    plans.append((q,dict(q),stem.replace(o,n)))
    print('#%d rid%d pick=%s ans=[%s] 命中1  剥 %s -> 空位'%(qid,q['resource_id'],q['pickable'],q['answer'],o))
b={'total':ro.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
   'pool':ro.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',b,'计划剥离',len(plans))
ro.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd32_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
for q,old,nstem in plans:
    qid=q['id']
    json.dump(old,open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(nstem,qid))
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D32',q['qtype'],q['has_answer'],old['stem'],old['options'],old['answer'],old['analysis'],old['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D32-FIX','FIX','题干误取解析版填入比较符号，回源学生版空位还原为双空格；答案与解析不动；条件式符号保留','d32',ts))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
        (q['resource_id'],q['resource_id'],q['resource_id']))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
for qid in FIX:
    c=w.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    if c: print('#%d 题干: %s'%(qid,c['stem'][:80]))
w.close()
