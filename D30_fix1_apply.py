# -*- coding: utf-8 -*-
"""D30-FIX2 族1 高置信 44 题剥选项尾答案标注。用法: python D30_fix1_apply.py [--apply]"""
import sqlite3, os, sys, re, json, datetime, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
tail=re.compile(r'\s*【\s*[\d\s]*\s*题?\s*答案(?:及解析|分析|版)?\s*】\s*[A-Za-z]?\s*[−-]?\s*$')
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')
img=re.compile(r'【IMG:[^】]*】')

def grade(t):
    if not t: return 'EMPTY'
    if re.search(r'[<>=]',t): return 'OP'
    if re.search(r'[−-]{2,}',t): return 'DASH'
    if re.fullmatch(r'\d{5,}',t): return 'LONGNUM'
    if re.fullmatch(r'[①②③④⑤⑥⑦⑧⑨⑩]+',t): return 'CIRC'
    if re.fullmatch(r'\d+(\.\d+)?(个|°|°C|米|cm|个)?',t): return 'NUM'
    if re.fullmatch(r'[A-Za-z][A-Za-z\'’ ,.\-]{8,}',t): return 'EN'
    if re.fullmatch(r'[\u4e00-\u9fa5]{2,12}',t): return 'ZH'
    return 'OTHER'
WHITE={'NUM','CIRC','EN','ZH'}

db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
plan=[]
for q in db.execute("SELECT * FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    if not (q['answer'] or '').strip(): continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    hit=[(i,o) for i,o in enumerate(opts) if ann.search(o)]
    if not hit: continue
    stem=q['stem'] or ''
    if re.search(r'−\s*−\s*−',stem) or '有理数 ， 在' in stem: continue
    new=list(opts); ok=True; grades=[]
    for i,o in hit:
        no=tail.sub('',o); new[i]=no
        if '【IMG:' in no: ok=False; break
        t=img.sub('',no).strip(); g=grade(t); grades.append(g)
        if g not in WHITE: ok=False; break
    if ok: plan.append((q,opts,new))

print('放量拟修',len(plan),'题')
for q,old,new in plan:
    print('#%d rid%s ans=%s'%(q['id'],q['resource_id'],q['answer']))
    print('  旧:',[o[:30] for o in old])
    print('  新:',[o[:30] for o in new])
before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',before)
db.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd30b_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
rids=set()
for q,old,new in plan:
    rids.add(q['resource_id'])
    dd={k:q[k] for k in q.keys()}
    json.dump(dd,open(os.path.join(bk,f"{q['id']}.json"),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET options=? WHERE id=?",(json.dumps(new,ensure_ascii=False),q['id']))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
     (q['id'],q['resource_id'],'D30-FIX2','FIX','选项尾独立答案标注【N题答案】/【答案】X 剥离，保留完整选项本体；答案与解析未改','d30',ts))
for rid in rids:
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",(rid,rid,rid))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('\n已落盘 备份',bk,'基线',after)
# 复核残留标注
left=0
for q,_,_ in plan:
    o=json.loads(w.execute("SELECT options FROM questions WHERE id=?",(q['id'],)).fetchone()['options'])
    if any(ann.search(x) for x in o): left+=1
print('残留标注题数:',left)
w.close()
