# -*- coding: utf-8 -*-
"""D26 M02 破图族处置：可修复留档，不可修复备份归档后物理删除。
用法: python D26X_del.py            # dry-run 预检
      python D26X_del.py --apply   # 正式落盘
"""
import sqlite3, os, sys, csv, json, time, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv

ACT_DETAIL={
 'DEL_SRC':'M02破图回源不可恢复(源端碎图/老doc/入库占位)，重抽不可重建，物理删除',
 'DEL_NOANS':'M02缺答案，机器不猜答案，物理删除',
 'DEL_IMGANS':'M02答案字段为图片，机器不猜答案，物理删除',
 'DEL_FRAG':'M02无在位真位图，全碎/占位，物理删除',
 'EDGE_WMF':'M02关键题干/选项由wmf占位承载，前端空白不可用，物理删除',
}
DEL_ACTS=set(ACT_DETAIL)

plan=[]
with open(r'E:\jin\netclass\scratch\D26\D26X_处置清单.csv',encoding='utf-8-sig') as f:
    for r in csv.DictReader(f): plan.append(r)
dels=[r for r in plan if r['action'] in DEL_ACTS]
keeps=[r for r in plan if r['action']=='KEEP']
print('待删',len(dels),'保留',len(keeps))

# 护栏复核（删除前逐条）
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
ids=[int(r['qid']) for r in dels]; ph='%s'%','.join('?'*len(ids))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",ids))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",ids))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",ids))
EX={1203066,1202862,1048129,143400,807060}
guard=[q for q in ids if q in g or q in an or q in mb or q in EX]
print('护栏命中(须跳过):',guard)

before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'txt_bad':db.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
        'golden':db.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
        'answers':db.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],
        'manual':db.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('删除前基线',before)

# 预检：待删题现状
from collections import Counter
c=Counter(); pool1=0; missing=0
rows_q=[]
for r in dels:
    qid=int(r['qid'])
    q=db.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: missing+=1; continue
    c[r['action']]+=1
    if q['pickable']==1: pool1+=1
    rows_q.append((q,r['action']))
print('分档',dict(c),'缺失',missing,'在池pickable=1:',pool1)
for r in keeps:
    q=db.execute("SELECT id,pickable,txt_bad FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    print('  KEEP',r['qid'],dict(q) if q else 'MISSING')
db.close()

if not APPLY:
    print('\n[dry-run] 未写库。加 --apply 执行备份归档删除。')
    sys.exit(0)

# ===== 正式落盘 =====
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bkdir=os.path.join(config.DATA_DIR,'backup',f'd26m02_{ts}')
os.makedirs(bkdir,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
# 归档宽表（若不存在则建）
w.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
 qid TEXT,rid TEXT,src TEXT,qtype TEXT,has_answer TEXT,stem TEXT,options TEXT,
 answer TEXT,analysis TEXT,images TEXT,at TEXT)""")
n=0; affected_rids=set()
for q,act in rows_q:
    qid=q['id']; rid=q['resource_id']; affected_rids.add(rid)
    # 1) 全字段 JSON 备份
    payload={k:q[k] for k in q.keys()}
    with open(os.path.join(bkdir,f'{qid}.json'),'w',encoding='utf-8') as f:
        json.dump(payload,f,ensure_ascii=False,indent=1)
    # 2) 归档宽表
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,rid,act,q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    # 3) 留痕
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
        VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,'D26-M02-DEL','DELETE',ACT_DETAIL[act],'d26m02',ts))
    # 4) 物理删除
    w.execute("DELETE FROM questions WHERE id=?",(qid,))
    n+=1
# 刷新受影响卷计数
for rid in affected_rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
        (rid,rid,rid))
w.commit()

after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'txt_bad':w.execute("SELECT COUNT(*) FROM questions WHERE txt_bad=1").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
       'golden':w.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
       'answers':w.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],
       'manual':w.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('\n已删除',n,'备份目录',bkdir)
print('删除后基线',after)
print('护栏不变:',after['golden']==before['golden'] and after['answers']==before['answers'] and after['manual']==before['manual'])
# KEEP 仍在
for r in keeps:
    q=w.execute("SELECT id,pickable FROM questions WHERE id=?",(int(r['qid']),)).fetchone()
    print('  KEEP仍在',r['qid'],dict(q) if q else 'MISSING!!')
w.close()
