# -*- coding: utf-8 -*-
"""D39c 复扫残留第三批: 1865968/2126101 同型错挂修复。
库内题干=源卷第68题(a>-3,{x+1<a;2x-1>=x+2}无解,选B); 解析错挂第66题方程组复合解答。
"""
import os, sys, sqlite3, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

ANA=('【分析】分别求得不等式组中每一个不等式的解集，再根据不等式组无解以及 a>-3 解答即可。\n'
 '【详解】解不等式 x+1<a，得 x<a-1；解不等式 2x-1≥x+2，解得 x≥3；'
 '∵关于 x 的不等式组 {x+1<a, 2x-1≥x+2} 无解，∴a-1≤3，解得 a≤4；'
 '又 a>-3，且 a 为整数，∴a 的值为 -2,-1,0,1,2,3,4 共 7 个，故选 B。')

FIX={
 1865968:dict(answer='B', images=None, set_has=1, qtype='choice', ana=ANA, code='D39-FIX-MISMATCH',
   detail='rid732393 不等式组无解个数选择(源卷第68题,a>-3,{x+1<a;2x-1≥x+2}); 解析错挂第66题方程组{x-y=a+3;2x+y=5a}复合解答; 解析版p41读图双佐证; 答案7(纯数字)→B(7个); qtype solve→choice; 回填第68题不等式组详解'),
 2126101:dict(answer='B', images='[]', set_has=1, qtype='choice', ana=ANA, code='D39-FIX-MISMATCH',
   detail='rid739493 同题多卷(源卷第68题,a>-3,{x+1<a;2x-1≥x+2}); 解析错挂第66题方程组复合解答, 错位详解截图p739493_p40_2.png剥离; 解析版p41读图双佐证; 答案7→B(7个); qtype solve→choice; 回填第68题不等式组详解'),
}

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=[]
for qid,fx in FIX.items():
    q=con.execute('select * from questions where id=?',(qid,)).fetchone()
    if not q: print('缺失',qid); continue
    g=con.execute('select count(*) c from golden_truth where qid=?',(qid,)).fetchone()['c']
    a=con.execute('select count(*) c from answers where question_id=?',(qid,)).fetchone()['c']
    m=con.execute('select count(*) c from manual_block where qid=?',(qid,)).fetchone()['c']
    guard=(g+a+m>0) or qid in EX
    print('='*60); print(qid,'rid',q['resource_id'],'qtype',q['qtype'],'护栏',g,a,m,'->',('跳过' if guard else '可修'))
    print('OLD ans:',repr(q['answer']),'NEW:',repr(fx['answer']),'qtype:',q['qtype'],'->',fx.get('qtype'))
    print('OLD imgs:',q['images'])
    print('OLD ana:',(q['analysis'] or '')[:80])
    if not guard: rows.append((q,fx))
con.close()
if not APPLY: print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd39c_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute('PRAGMA busy_timeout=900000')
for q,fx in rows:
    qid=q['id']; rid=q['resource_id']
    json.dump({k:q[k] for k in q.keys()},open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",(qid,rid,fx['code'],q['qtype'],q['has_answer'],q['stem'],q['options'],q['answer'],q['analysis'],q['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,rid,fx['code'],'FIX',fx['detail'],'d39',ts))
    sets=['answer=?','analysis=?','has_answer=?']
    args=[fx['answer'],fx['ana'],fx['set_has']]
    if fx['images'] is not None:
        sets.append('images=?'); args.append(fx['images'])
    if fx.get('qtype'):
        sets.append('qtype=?'); args.append(fx['qtype'])
    args.append(qid)
    w.execute(f"UPDATE questions SET {','.join(sets)} WHERE id=?",args)
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
    print('已落盘',qid)
w.commit(); w.close(); print('备份',bk)
