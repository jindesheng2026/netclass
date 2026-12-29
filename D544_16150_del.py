# -*- coding: utf-8 -*-
"""D544 rid16150 二次函数.doc 碎片族出池。dry-run 默认, --apply 落盘。
保留 7 道 choice(068/069/070/071/072/073/074), 其余 29 条不可修出池。护栏全0。"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
RID=16150
# code:detail
DEL={
 1057066:('FRAG','知识点总结填空伪题,解析式全塌成图碎片,无题目对象'),
 1057067:('FRAG','知识点平移总结伪题,公式图碎片,无设问'),
 1057075:('ANS_DIRTY','选择8被错切成fill,选项缺失,答案污染为"C （二）填空：",不可重建'),
 2157766:('MISSANA','填空题干解析式图碎片,答案空解析空,源卷答案版无可靠回填'),
 1057079:('ANS_DIRTY','填空答案串入他题选择字母"D D",无选项,解析式碎片,不可修'),
 2157767:('MISSANA','填空题干解析式图碎片,答案空解析空'),
 2157768:('MISSANA','填空题干解析式塌陷,答案空解析空'),
 1057084:('MISSANA','填空题干解析式图碎片,答案空解析空'),
 1057086:('MISSANA','解答大题答案空解析空,源卷解答答案版空白,不可作答'),
 1057087:('MISSANA','解答大题答案空解析空,源卷解答答案版空白'),
 1057088:('MISSANA','解答大题三问答案空解析空,源卷解答答案版空白,不可作答'),
 1057089:('MISSANA','解答大题答案空解析空,源卷解答答案版空白'),
 1057090:('MISSANA','解答大题14图碎片,答案空解析空'),
 1057091:('FRAG','答案版理解新知知识点总结残片,非题目'),
 1057092:('FRAG','理解新知口诀残片"上减增低…",非题目'),
 1057093:('FRAG','选择答案字母串"B 2、C 3…",非题目'),
 1057094:('FRAG','填空答案串残片"直线x=-3…",非题目'),
 1057095:('FRAG','填空答案串残片,非题目'),
 1057096:('FRAG','理解新知答案残片,非题目'),
 1057097:('FRAG','理解新知答案残片+章节头,非题目'),
 1057098:('FRAG','选择答案字母串,非题目'),
 1057100:('FRAG','填空答案串残片,非题目'),
 1057101:('FRAG','填空答案串残片,非题目'),
 1057102:('FRAG','解答答案串+章节头+整页碎片,非题目'),
 1057103:('FRAG','理解新知答案残片,非题目'),
 1057104:('FRAG','理解新知答案残片+章节头,非题目'),
 1057107:('FRAG','填空答案串残片,非题目'),
 1057108:('FRAG','填空答案串残片,非题目'),
 1057109:('FRAG','解答答案串+章节头碎片,非题目'),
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
    print('#%d [%s] %s ha=%d 图%d 题长%d 答长%d'%(
        q['id'],DEL[qid][0],q['qtype'],q['has_answer'],len(json.loads(q['images'] or '[]')),
        len(q['stem'] or ''),len(q['answer'] or '')))
before={'total':db.execute('SELECT COUNT(*) FROM questions').fetchone()[0],
        'pool':db.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]}
print('删除前基线',before)
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 备份归档后物理删除。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd544_16150_{ts}'); os.makedirs(bk,exist_ok=True)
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
print('已删除',n,'备份',bk,'删除后基线',after)
w.close()
