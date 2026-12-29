# -*- coding: utf-8 -*-
"""D541 定点修复 #1957751：分式/根号排版塌陷重建；答案推导正确(-4√3)。dry-run 默认。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
import config
APPLY='--apply' in sys.argv
QID=1957751
NEW_STEM='求代数式 (2m²+4m)/(m−2) · (m²−4m+4)/m 的值，其中 m=√(3)−1．'
NEW_ANSWER='−4√(3)'
NEW_ANA=('此题考查了分式的化简求值、完全平方公式、平方差公式、二次根式的运算，先把分式化成最简，'
'再把 m=√(3)−1 代入，通过二次根式的运算法则即可求解，熟练掌握运算法则是解题的关键．\n'
'解：(2m²+4m)/(m−2) · (m²−4m+4)/m\n'
'= 2m(m+2)/(m−2) · (m−2)²/m\n'
'= 2(m+2)(m−2)\n'
'= 2m²−8，\n'
'当 m=√(3)−1 时，\n'
'原式=2×(√(3)−1)²−8\n'
'=2×(4−2√(3))−8\n'
'=8−4√(3)−8\n'
'=−4√(3)．')

con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
q=con.execute('SELECT * FROM questions WHERE id=?',(QID,)).fetchone()
assert q, '题不在库'
g=con.execute('SELECT count(*) FROM golden_truth WHERE qid=?',(QID,)).fetchone()[0]
a=con.execute('SELECT count(*) FROM answers WHERE question_id=?',(QID,)).fetchone()[0]
m=con.execute('SELECT count(*) FROM manual_block WHERE qid=?',(QID,)).fetchone()[0]
assert g+a+m==0, '护栏题不改'
print('旧 STEM:',q['stem'])
print('旧 ANSWER:',repr(q['answer']))
print('旧 ANA:',q['analysis'][:120])
print('新 STEM:',NEW_STEM)
print('新 ANSWER:',NEW_ANSWER)
print('新 ANA:',NEW_ANA)
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd541_{ts}'); os.makedirs(bk,exist_ok=True)
json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{QID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(QID,q['resource_id'],'D541-FIX',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (QID,q['resource_id'],'D541-FIX','FIX','分式/根号排版塌陷重建，答案规范为−4√(3)','d541',ts))
w.execute("UPDATE questions SET stem=?,answer=?,analysis=? WHERE id=?",(NEW_STEM,NEW_ANSWER,NEW_ANA,QID))
w.commit(); w.close()
print('已落盘，备份',bk)
