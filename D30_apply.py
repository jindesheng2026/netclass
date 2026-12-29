# -*- coding: utf-8 -*-
"""D30 apply：FIX #1264431 剥D标注；DEL #1905626 冗余壳、#2187128/#2187085/#1775322 点拨/标题空壳。
用法: python D30_apply.py          dry-run
      python D30_apply.py --apply
"""
import sqlite3, os, sys, json, datetime, re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
FIX_ID=1264431
DEL_IDS=[1905626,2187128,2187085,1775322]
ANN=re.compile(r'\s*【\s*[\d\s]*\s*题?\s*答案\s*】\s*[A-Za-z]?\s*$')

db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row

# 护栏
ph='%s'%','.join('?'*(len(DEL_IDS)+1))
g=set(x[0] for x in db.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({ph})",[FIX_ID]+DEL_IDS))
an=set(x[0] for x in db.execute(f"SELECT question_id FROM answers WHERE question_id IN ({ph})",[FIX_ID]+DEL_IDS))
mb=set(x[0] for x in db.execute(f"SELECT qid FROM manual_block WHERE qid IN ({ph})",[FIX_ID]+DEL_IDS))
EX={1203066,1202862,1048129,143400,807060}
print('护栏命中 golden',g,'answers',an,'manual',mb,'EX',[x for x in [FIX_ID]+DEL_IDS if x in EX])

fq=db.execute("SELECT * FROM questions WHERE id=?",(FIX_ID,)).fetchone()
opts=json.loads(fq['options'])
print('\n[FIX] #%d rid=%s ans=%s'%(FIX_ID,fq['resource_id'],fq['answer']))
print('  旧选项:',opts)
no=ANN.sub('',opts[3])
opts[3]=no
print('  新选项:',opts,' 本体非空:',bool(no.strip()))

for d in DEL_IDS:
    q=db.execute("SELECT * FROM questions WHERE id=?",(d,)).fetchone()
    print('\n[DEL] #%d rid=%s seq=%s %s pick=%s ha=%s ans=%s'%(d,q['resource_id'],q['seq'],q['qtype'],q['pickable'],q['has_answer'],q['answer']))
    print('  stem:',(q['stem'] or '')[:80])
    print('  analysis:',(q['analysis'] or '')[:50],' images:',(q['images'] or '')[:50])

before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('\n删前基线',before)
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd30_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
w.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
 qid TEXT,rid TEXT,src TEXT,qtype TEXT,has_answer TEXT,stem TEXT,options TEXT,
 answer TEXT,analysis TEXT,images TEXT,at TEXT)""")

# FIX 备份+更新
old={k:fq[k] for k in fq.keys()}
json.dump(old,open(os.path.join(bk,f'{FIX_ID}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(opts,ensure_ascii=False),FIX_ID))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
 (FIX_ID,fq['resource_id'],'D30-FIX','FIX','选项D尾挂独立答案标注【6题答案】被错并入，剥离保留选项本体15；答案A=8与解析x=8核验一致','d30',ts))

DEL_DETAIL={
 1905626:'点拨句“勾股结合…”误入题干、题型solve错挂；同卷#1905632完整在池fill副本承载同题（题干/答案2/解析/图齐全），冗余坏壳出池',
 2187128:'技巧框点拨条目“旋转构造…”误入题干，无题面/无解析/无答案/无图，空壳不可修复',
 2187085:'技巧框点拨条目“线段关系…”误入题干，无题面/解析/答案/图，空壳不可修复',
 1775322:'章节标题“根的判别式与根与系数的关系的综合应用”误入题干，无题面/解析/答案/图，空壳不可修复',
}
for d in DEL_IDS:
    q=w.execute("SELECT * FROM questions WHERE id=?",(d,)).fetchone()
    dd={k:q[k] for k in q.keys()}
    json.dump(dd,open(os.path.join(bk,f'{d}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
     VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
     (d,q['resource_id'],'D30-TIPEMPTY',q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
     (d,q['resource_id'],'D30-DEL','DELETE',DEL_DETAIL[d],'d30',ts))
    w.execute("DELETE FROM questions WHERE id=?",(d,))

# 刷新受影响卷计数（删除前收集 rid）
affected_rids={fq['resource_id']}
for d in DEL_IDS:
    r=w.execute("SELECT resource_id FROM questions WHERE id=?",(d,)).fetchone()
    if r: affected_rids.add(r['resource_id'])
for rid in affected_rids:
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
chk=w.execute("SELECT options FROM questions WHERE id=?",(FIX_ID,)).fetchone()
print('FIX 复核 D选项:',json.loads(chk['options'])[3])
for d in DEL_IDS:
    print('DEL #%d 残留:'%d,w.execute("SELECT COUNT(*) FROM questions WHERE id=?",(d,)).fetchone()[0])
w.close()
