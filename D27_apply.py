# -*- coding: utf-8 -*-
"""D27 处置：#1729264 修复方程分隔符；#2181974 全图不可重建删除；#1729288 manual_block 跳过。
用法: python D27_apply.py          # dry-run
      python D27_apply.py --apply
"""
import sqlite3, os, sys, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row

FIX_ID=1729264
DEL_ID=2181974
SKIP=1729288  # manual_block 保护

def fix_text(stem, ana):
    ns=stem.replace('2x+y+3z=53x−y−2z=1','2x+y+3z=5；3x−y−2z=1')
    na=ana.replace('2x+y+3z=5①3x−y−2z=1②','2x+y+3z=5①；3x−y−2z=1②')
    return ns,na

# 修复题预检
fq=db.execute("SELECT * FROM questions WHERE id=?",(FIX_ID,)).fetchone()
ns,na=fix_text(fq['stem'],fq['analysis'])
print('[FIX] #%d rid=%s ans=%s'%(FIX_ID,fq['resource_id'],fq['answer']))
print('  stem 变更:',fq['stem']!=ns,' analysis 变更:',fq['analysis']!=na)
print('  新stem:',ns)

# 删除题预检
dq=db.execute("SELECT * FROM questions WHERE id=?",(DEL_ID,)).fetchone()
print('[DEL] #%d rid=%s qt=%s ha=%s ans=%s'%(DEL_ID,dq['resource_id'],dq['qtype'],dq['has_answer'],dq['answer']))
print('  stem:',(dq['stem'] or '')[:80])
print('  options:',(dq['options'] or '')[:80])
# 护栏
ph='%s'%','.join('?'*2)
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",(FIX_ID,DEL_ID)))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",(FIX_ID,DEL_ID)))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",(FIX_ID,DEL_ID)))
print('护栏 FIX/DEL 命中 golden',g,'answers',an,'manual',mb)
before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('删前基线',before)
db.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd27_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
w.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
 qid TEXT,rid TEXT,src TEXT,qtype TEXT,has_answer TEXT,stem TEXT,options TEXT,
 answer TEXT,analysis TEXT,images TEXT,at TEXT)""")

# 修复：备份旧字段
old={k:fq[k] for k in fq.keys()}
json.dump(old,open(os.path.join(bk,f'{FIX_ID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("UPDATE questions SET stem=?, analysis=? WHERE id=?",(ns,na,FIX_ID))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
          (FIX_ID,fq['resource_id'],'D27-FIX','FIX','方程组多方程分隔符丢失拍平，按源卷补分号分隔；答案B=7核验正确','d27',ts))

# 删除：备份 + 归档 + 留痕
d={k:dq[k] for k in dq.keys()}
json.dump(d,open(os.path.join(bk,f'{DEL_ID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
 VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
 (DEL_ID,dq['resource_id'],'D27-WMFIMG',dq['qtype'],dq['has_answer'],dq['stem'],dq['options'],dq['answer'],dq['analysis'],dq['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
          (DEL_ID,dq['resource_id'],'D27-DEL','DELETE','题干成绩数据/四选项/解析排序众数中位数全由wmf栅格图承载，文本层不可重建，机器不看图核验答案，不可修复','d27',ts))
w.execute("DELETE FROM questions WHERE id=?",(DEL_ID,))
# 刷新受影响卷计数
for rid in (fq['resource_id'],dq['resource_id']):
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()

after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
       'golden':w.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
       'answers':w.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],
       'manual':w.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('\n已落盘。备份目录',bk)
print('删后基线',after)
# 复核
chk=w.execute("SELECT stem,analysis,pickable FROM questions WHERE id=?",(FIX_ID,)).fetchone()
print('FIX 复核 分隔符在位:', '；3x−y−2z=1' in chk['stem'], '；3x−y−2z=1②' in chk['analysis'], 'pick',chk['pickable'])
print('DEL 残留:',w.execute("SELECT COUNT(*) FROM questions WHERE id=?",(DEL_ID,)).fetchone()[0])
print('SKIP 1729288 仍在:',w.execute("SELECT COUNT(*) FROM questions WHERE id=?",(SKIP,)).fetchone()[0])
w.close()
