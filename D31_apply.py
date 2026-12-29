# -*- coding: utf-8 -*-
"""D31 #1775339 指数区间括号还原：x^m²−2 -> x^(m²−2)。用法: python D31_apply.py [--apply]"""
import sqlite3, os, sys, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
QID=1775339
OLD='(2−m)x^m²−2+5x−3=0'
NEW='(2−m)x^(m²−2)+5x−3=0'

db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
q=db.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
print('题干旧:',q['stem'])
print('命中OLD:',OLD in (q['stem'] or ''))
# 护栏
for t,col in [('golden_truth','qid'),('answers','question_id'),('manual_block','qid')]:
    r=db.execute(f"SELECT COUNT(*) FROM {t} WHERE {col}=?",(QID,)).fetchone()[0]
    print(t,'命中',r)
print('ans',q['answer'],'analysis在位',bool(q['analysis']))
before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',before)
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd31_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
old={k:q[k] for k in q.keys()}
json.dump(old,open(os.path.join(bk,f'{QID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
newstem=q['stem'].replace(OLD,NEW)
w.execute("UPDATE questions SET stem=? WHERE id=?",(newstem,QID))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
 (QID,q['resource_id'],'D31-FIX','FIX','OMML嵌套上标拍平致指数多项式缺括号；回源XML确认外层x指数整体为m²−2，按^()规范还原 x^(m²−2)；答案−2与解析m²−2=2核验一致','d31',ts))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(q['resource_id'],q['resource_id'],q['resource_id']))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
chk=w.execute("SELECT stem FROM questions WHERE id=?",(QID,)).fetchone()
print('复核题干:',chk['stem'])
w.close()
