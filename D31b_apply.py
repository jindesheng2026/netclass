# -*- coding: utf-8 -*-
"""D31b 指数括号还原批量落盘。用法: python D31b_apply.py [--apply]"""
import sqlite3, os, sys, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv

# qid: [(old,new), ...] 指数 ^() 还原；回源 OMML 已确认边界
FIX={
 1064934:[('x^m²-5','x^(m²-5)'),('x^m²﹣5','x^(m²-5)')],
 1064936:[('x^m²-2','x^(m²-2)'),('x^m²﹣2','x^(m²-2)')],
 1250977:[('x^m²-2','x^(m²-2)'),('x^m²﹣2','x^(m²-2)')],
 1247508:[('x^m²-2m+2','x^(m²-2m+2)')],
 1740049:[('x^m²−2m+2','x^(m²−2m+2)')],
 1738708:[('x^m²−2','x^(m²−2)')],
 1740764:[('x^m²−2m−1','x^(m²−2m−1)')],
 1740765:[('x^m²−5m+8','x^(m²−5m+8)')],
 2189020:[('x^k²−3k+2','x^(k²−3k+2)')],
}
EX={1203066,1202862,1048129,143400,807060}

ro=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); ro.row_factory=sqlite3.Row
plans=[]
for qid,pairs in FIX.items():
    q=ro.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: print('NF',qid); continue
    if qid in EX: print('护栏EX跳过',qid); continue
    g=ro.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(qid,)).fetchone()[0]
    a=ro.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(qid,)).fetchone()[0]
    m=ro.execute("SELECT COUNT(*) FROM manual_block WHERE qid=?",(qid,)).fetchone()[0]
    if g or a or m: print('护栏命中跳过',qid,g,a,m); continue
    stem,ana=q['stem'] or '',q['analysis'] or ''
    nstem,nana=stem,ana
    for o,n in pairs: nstem=nstem.replace(o,n); nana=nana.replace(o,n)
    plans.append((q,dict(q),nstem,nana))
    print('#%d rid%d pick=%s ans=[%s] 改题干=%s 改解析=%s'%(qid,q['resource_id'],q['pickable'],q['answer'],nstem!=stem,nana!=ana))
b_before={'total':ro.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
          'pool':ro.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',b_before)
ro.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd31b_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
for q,old,nstem,nana in plans:
    qid=q['id']
    json.dump(old,open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=?,analysis=? WHERE id=?",(nstem,nana,qid))
    # 归档宽表留改前全字段
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D31b',q['qtype'],q['has_answer'],old['stem'],old['options'],old['answer'],old['analysis'],old['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D31b-FIX','FIX','OMML嵌套上标拍平致指数多项式缺括号；回源XML确认外层底数指数整体边界，按^()规范还原；答案与解析核验一致','d31b',ts))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
        (q['resource_id'],q['resource_id'],q['resource_id']))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
for qid in FIX:
    c=w.execute("SELECT stem,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print('#%d 题干: %s'%(qid,(c['stem'] or '')[:90]))
w.close()
