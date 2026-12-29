# -*- coding: utf-8 -*-
"""D34 #1923123 回源对齐：pdf 解析版第10题题干/解析下标换行切段还原。用法: python D34_apply.py [--apply]"""
import sqlite3, os, sys, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
QID=1923123
EX={1203066,1202862,1048129,143400,807060}

NEW_STEM=('关于𝑥的方程𝑎(𝑥 + 𝑚 + 2)² +𝑏 = 0（𝑎，𝑚，𝑏均为常数，𝑎 ≠ 0）'
          '的解是𝑥1 = −1，𝑥2 = 3，则方程𝑎(𝑥 + 𝑚)² +𝑏 = 0的解是 ．')
NEW_ANA=('本题考查了一元二次方程的解．可把方程𝑎(𝑥 + 𝑚)² +𝑏 = 0看作关于𝑥−2的一元二次方程，'
         '从而得到𝑥−2 = −1或𝑥−2 = 3，解之即可得出结论．\n'
         '解：可把方程𝑎(𝑥 + 𝑚)² +𝑏 = 0看作关于𝑥−2的一元二次方程，\n'
         '∵关于𝑥的方程𝑎(𝑥 + 𝑚 + 2)² +𝑏 = 0的解是𝑥1 = −1，𝑥2 = 3，\n'
         '∴关于𝑥−2的方程𝑎(𝑥 + 𝑚)² +𝑏 = 0的解是𝑥−2 = −1或𝑥−2 = 3，\n'
         '∴𝑥 = 1或𝑥 = 5．\n'
         '故答案为：𝑥 = 1或𝑥 = 5．')
# 蓝本断言：关键式在位
for tok in ['𝑥1 = −1','𝑥2 = 3','𝑥 = 1或𝑥 = 5','𝑥−2 = −1','𝑥−2 = 3']:
    assert tok in NEW_STEM+NEW_ANA, tok

ro=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); ro.row_factory=sqlite3.Row
q=ro.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
if not q: print('NF'); sys.exit()
g=ro.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(QID,)).fetchone()[0]
a=ro.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(QID,)).fetchone()[0]
m=ro.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(QID,)).fetchone()[0]
print('护栏: EX=%s golden=%d answers=%d manual=%d pick=%s'%(QID in EX,g,a,m,q['pickable']))
if QID in EX or g or a or m:
    print('护栏命中，跳过'); ro.close(); sys.exit()
print('OLD STEM:',repr(q['stem']))
print('NEW STEM:',repr(NEW_STEM))
print('OLD ANA :',repr(q['analysis']))
print('NEW ANA :',repr(NEW_ANA))
print('ANS(不动):',repr(q['answer']))
b={'total':ro.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
   'pool':ro.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',b)
ro.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd34_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
json.dump(dict(q),open(os.path.join(bk,f'{QID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("UPDATE questions SET stem=?,analysis=? WHERE id=?",(NEW_STEM,NEW_ANA,QID))
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
    (QID,q['resource_id'],'D34',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (QID,q['resource_id'],'D34-FIX','FIX','pdf解析版第10题题干/解析下标x1/x2被换行切段、下标数字丢失并混入下题标题横幅；回源pdf解析版逐字对齐还原，答案核验一致不动','d34',ts))
w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
    answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
    (q['resource_id'],q['resource_id'],q['resource_id']))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
c=w.execute("SELECT stem,analysis FROM questions WHERE id=?",(QID,)).fetchone()
print('回读 STEM:',c['stem']); print('回读 ANA:',c['analysis'])
w.close()
