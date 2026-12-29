# -*- coding: utf-8 -*-
"""D544 rid735246 重复/残缺副本去重出池。dry-run 默认, --apply 落盘。
主本保留: 294/271/272/273/274/276/277/306/283。护栏全0。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
RID=735246
DEL={
 2188500:('DUP','填11重复副本(双括号格式),主本#1729294'),
 2188501:('DUP','填12重复副本(双括号),主本#1729271'),
 1729295:('DUP','填12重复副本,主本#1729271'),
 1729296:('DUP','填13重复副本,主本#1729272'),
 1729297:('DUP','填14重复副本,主本#1729273'),
 1729298:('DUP_LEAK','填15重复副本且题干尾部泄答案240,主本#1729274题干干净'),
 1729300:('DUP_LEAK','填17重复副本且题干尾部泄答案44,主本#1729276题干干净'),
 1729301:('DUP','填18重复副本,主本#1729277'),
 1729282:('TRUNC','解23残缺副本,ANA/ANS全空,主本#1729306信息更全'),
 1729307:('DUP','解24重复副本,主本#1729283'),
}
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
ids=list(DEL); ph=','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
guard=[q for q in ids if q in g or q in an or q in mb or q in EX]
print('护栏命中(跳过):',guard)
plan=[]
for qid in ids:
    q=db.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print(qid,'MISSING'); continue
    if q['id'] in guard: continue
    plan.append((q,DEL[qid][0],DEL[qid][1]))
    print('#%d seq%s [%s] pick=%d ha=%d 题长%d 答长%d'%(
        q['id'],q['seq'],q['qtype'],q['pickable'],q['has_answer'],len(q['stem'] or ''),len(q['answer'] or '')))
before={'total':db.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('删除前基线',before); db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 备份归档后物理删除。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd544_735246_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0
for q,act,detail in plan:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,rid,'D544-'+act,q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D544-'+act,'DELETE',detail,'d544',ts))
    w.execute('DELETE FROM questions WHERE id=?',(qid,)); n+=1
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(RID,RID,RID))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已删除',n,'备份',bk,'删除后基线',after); w.close()
