# -*- coding: utf-8 -*-
"""D38 第二批删除: 2141302 多空答案需按空序重组(机器不重组); 2105588 三问大题题干塌陷多空错位不可重建。护栏跳过。dry-run 默认, --apply 落盘。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
DEL={
2141302:('DEL_MULTIBLANK','多空推理填空,答案仅摘末值∠DEB,完整答案串在解析尾,需按7空序重组,机器不承担多空重组'),
2105588:('DEL_FRAG','三问数轴动点大题,题干变量字母/条件句大面积塌陷,answer(1)值串到(2)行错位,不可机器重建'),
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
    print('#%d rid%s [%s] pick=%d 图%d 题长%d 答长%d 析长%d'%(
        q['id'],q['resource_id'],q['qtype'],q['pickable'],len(json.loads(q['images'] or '[]')),
        len(q['stem'] or ''),len(q['answer'] or ''),len(q['analysis'] or '')))
before={'total':db.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('删除前基线',before)
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 备份归档后物理删除。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd38del2_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
n=0; rids=set()
for q,act,detail in plan:
    qid=q['id']; rid=q['resource_id']; rids.add(rid)
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,rid,'D38-'+act,q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D38-'+act,'DELETE',detail,'d38',ts))
    w.execute('DELETE FROM questions WHERE id=?',(qid,)); n+=1
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
       'pool':w.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('已删除',n,'备份',bk,'删除后基线',after)
w.close()
