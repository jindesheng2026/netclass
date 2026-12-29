# -*- coding: utf-8 -*-
"""定点 #1648094: 源卷教师版答案疑误留档打标。仅改 txt_bad/txt_reason, 不动 answer/analysis/stem/options/images。dry-run, --apply 落盘。"""
import os,sys,sqlite3,json,datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
qid=1648094
con=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); con.row_factory=sqlite3.Row
r=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
if not r:
    print('不在库'); sys.exit(1)
gt={x[0] for x in con.execute('SELECT qid FROM golden_truth')}
mb={x[0] for x in con.execute('SELECT qid FROM manual_block')}
ans={x[0] for x in con.execute('SELECT question_id FROM answers')}
guard=[n for n,s in (('GT',qid in gt),('MB',qid in mb),('ANS',qid in ans)) if s]
print('护栏:',guard if guard else '全0')
EX={1203066,1202862,1048129,143400,807060}
print('豁免:', qid in EX)
print('OLD txt_bad=%s txt_reason=%s'%(r['txt_bad'],r['txt_reason']))
print('ANS:',repr(r['answer']),' ANA尾:',repr((r['analysis'] or '')[-60:]))
NEW_REASON='源卷教师版答案疑误：解析把题干加号+|c-a|误写减号,②情形得0;独立验算两情形和均为2,正确答案应为2,待人工定夺;未改写answer/analysis'
print('NEW txt_bad=1 txt_reason=%s'%NEW_REASON)
con.close()
if guard or qid in EX:
    print('护栏/豁免命中, 不落盘'); sys.exit(0)
if not APPLY: print('[dry-run]'); sys.exit(0)
ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd578_note_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
json.dump({k:r[k] for k in r.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
    VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,r['resource_id'],'D578-SUSPECT',r['qtype'],r['has_answer'],r['stem'],r['options'],r['answer'],r['analysis'],r['images'],ts))
w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (qid,r['resource_id'],'D578-SUSPECT','HOLD',NEW_REASON,'d578',ts))
w.execute('UPDATE questions SET txt_bad=1, txt_reason=? WHERE id=?',(NEW_REASON,qid))
w.commit(); w.close(); print('备份',bk)
