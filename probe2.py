# -*- coding: utf-8 -*-
import os,sys,sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
QIDS=[13604,1868851,2136389,2141302,1667008,1648094,1873639,2140742,2147637,
2141497,1861420,2092222,2149494,2105588,1873941,2258472,1850154,1872655,
1291575,1957751,1946199,1964468,1946729,1948655,1963841,1947403,1291498,
1947259,1949192,1245638,1921192,1898926,1779349,1912396,1924191,2185186,1916510]
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
gt={r[0] for r in db.execute('SELECT qid FROM golden_truth')}
mb={r[0] for r in db.execute('SELECT qid FROM manual_block')}
ans={r[0] for r in db.execute('SELECT question_id FROM answers')}
def log(q):
    rows=db.execute('SELECT code,action,uid,substr(detail,1,40) FROM q_review_log WHERE qid=? ORDER BY id DESC LIMIT 2',(q,)).fetchall()
    return ' | '.join('%s/%s/%s'%(r[0],r[1],r[2]) for r in rows)
for q in QIDS:
    row=db.execute('SELECT id,resource_id,seq,qtype,pickable,has_answer,length(stem),length(options),length(answer),length(analysis),images FROM questions WHERE id=?',(q,)).fetchone()
    if not row:
        bak=db.execute('SELECT qid,rid,src FROM _pool_del_bak_full WHERE qid=? ORDER BY at DESC LIMIT 1',(q,)).fetchone()
        print('#%s 已删/不在库 备份=%s 日志=%s'%(q,bak,log(q)))
        continue
    _,rid,seq,qt,pk,ha,ls,lo,la,lana,img=row
    flags=[]
    if q in gt: flags.append('GT')
    if q in mb: flags.append('MB')
    if q in ans: flags.append('ANS')
    print('#%s rid=%s seq=%s qt=%s pk=%s ha=%s | s=%s o=%s a=%s an=%s | %s | %s | %s'%(q,rid,seq,qt,pk,ha,ls,lo,la,lana,(img or '')[:40],','.join(flags),log(q)))
db.close()
