# -*- coding: utf-8 -*-
"""D30 族1 放量 dry-run v3：高置信白名单（纯数值/量词/短短语/圈码/英文完整句），清单落 CSV。"""
import sqlite3, os, sys, re, json, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
tail=re.compile(r'\s*【\s*[\d\s]*\s*题?\s*答案(?:及解析|分析|版)?\s*】\s*[A-Za-z]?\s*[−-]?\s*$')
ann=re.compile(r'【\s*[\d\s]*\s*题?\s*答案')
img=re.compile(r'【IMG:[^】]*】')

def grade(t):
    if not t: return 'EMPTY'
    if re.search(r'[<>=]',t): return 'OP'          # 式子/不等式
    if re.search(r'[−-]{2,}',t): return 'DASH'
    if re.fullmatch(r'\d{5,}',t): return 'LONGNUM'
    if re.fullmatch(r'[①②③④⑤⑥⑦⑧⑨⑩]+',t): return 'CIRC'
    if re.fullmatch(r'\d+(\.\d+)?(个|°|°C|米|cm|个)?',t): return 'NUM'
    if re.fullmatch(r'[A-Za-z][A-Za-z\'’ ,.\-]{8,}',t): return 'EN'
    if re.fullmatch(r'[\u4e00-\u9fa5]{2,12}',t): return 'ZH'
    return 'OTHER'

WHITE={'NUM','CIRC','EN','ZH'}
fix=[]; skip={}
def sk(qid,why): skip.setdefault(why,[]).append(qid)

for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,pickable FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in answ or q['id'] in mb: continue
    if not (q['answer'] or '').strip(): sk(q['id'],'缺答案'); continue
    try: opts=json.loads(q['options'] or '[]')
    except: continue
    hit=[(i,o) for i,o in enumerate(opts) if ann.search(o)]
    if not hit: continue
    stem=q['stem'] or ''
    if re.search(r'−\s*−\s*−',stem) or '有理数 ， 在' in stem: sk(q['id'],'题干塌陷'); continue
    new=list(opts); ok=True; why=''; grades=[]
    for i,o in hit:
        no=tail.sub('',o); new[i]=no
        if '【IMG:' in no: ok=False; why='图选项'; break
        t=img.sub('',no).strip(); g=grade(t); grades.append(g)
        if g not in WHITE: ok=False; why=g; break
    if ok: fix.append(dict(qid=q['id'],rid=q['resource_id'],qt=q['qtype'],ans=q['answer'],
        grade='/'.join(grades), after=' || '.join(new[i] for i,_ in hit)[:80]))
    else: sk(q['id'],why)

print('拟修',len(fix),'题')
for k,v in skip.items(): print(' ',k,len(v))
os.makedirs(r'E:\jin\netclass\scratch\D30',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D30\族1_可修.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(fix[0].keys())); w.writeheader(); w.writerows(fix)
for f in fix: print('#%d rid%s ans=%s [%s] | %s'%(f['qid'],f['rid'],f['ans'],f['grade'],f['after']))
db.close()
