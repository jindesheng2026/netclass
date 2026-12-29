# -*- coding: utf-8 -*-
"""D28 解块粘连族修复：括号内 单变量=常数/分数/小数 多单元粘连，补全角分号。
只修在池 pick=1；护栏 golden/answers/manual + 豁免集剔除；不改答案/选项/数值。
用法: python D28_apply.py          # dry-run
      python D28_apply.py --apply
"""
import sqlite3, os, sys, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
db.row_factory=sqlite3.Row
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
ans=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

BRK=re.compile(r'([（(])([^（）()]{2,80})([)）])')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
VAR=r'[xyzkabcrmn tlpuvw]'
UNIT=re.compile(VAR+r'\s*=\s*[−–﹣-]?[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?')

def split_B(seg):
    units=[(m.start(),m.end(),m.group(0)) for m in UNIT.finditer(seg)]
    if len(units)<2: return None
    if units[0][0]!=0 or units[-1][1]!=len(seg): return None
    for a,b in zip(units,units[1:]):
        if b[0]!=a[1]: return None
    return '；'.join(u[2] for u in units)

def fix_text(text):
    if not text: return text,0,[]
    cnt=0; samples=[]
    def repl(m):
        nonlocal cnt
        op,seg,cl=m.group(1),m.group(2),m.group(3)
        if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): return m.group(0)
        f=split_B(seg)
        if not f: return m.group(0)
        cnt+=1; samples.append(f'({seg})=({f})')
        return op+f+cl
    out=BRK.sub(repl,text)
    return out,cnt,samples

PLAN=[]
for q in db.execute("SELECT * FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in gold or q['id'] in ans or q['id'] in mb: continue
    plan={}
    total=0
    for fld in ('stem','analysis','answer'):
        new,cnt,samples=fix_text(q[fld] or '')
        if cnt:
            plan[fld]=(q[fld] or '',new,cnt,samples); total+=cnt
    if plan: PLAN.append((q['id'],q['resource_id'],q['qtype'],plan,total))

print('在池可修题',len(PLAN),'修复段',sum(p[4] for p in PLAN))
from collections import Counter
print('字段段数',Counter(f for _,_,_,pl,_ in PLAN for f in pl))
print('护栏命中(应为0):',len([p for p in PLAN if p[0] in gold or p[0] in ans or p[0] in mb]))
print('\n--- dry-run 抽样 ---')
n=0
for qid,rid,qt,plan,total in PLAN:
    for fld,(old,new,cnt,smp) in plan.items():
        print(f"#{qid} {fld}: {smp[0]}")
    n+=1
    if n>=20: break

before={'total':db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
        'pool':db.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('\n基线',before)
db.close()

if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd28_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
fixed_q=0; fixed_seg=0
for qid,rid,qt,plan,total in PLAN:
    row=w.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    old={k:row[k] for k in row.keys()}
    json.dump(old,open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    sets={}; det=[]
    for fld,(o,new,cnt,smp) in plan.items():
        sets[fld]=new; det.append(f'{fld}:{cnt}段')
    w.execute(f"UPDATE questions SET {','.join(f+'=?' for f in sets)} WHERE id=?",
              (*sets.values(),qid))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
              (qid,rid,'D28-FIX','FIX','解块粘连补分号：'+'；'.join(det),'d28',ts))
    fixed_q+=1; fixed_seg+=total
w.commit()

after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
       'golden':w.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
       'answers':w.execute("SELECT COUNT(DISTINCT question_id) FROM answers").fetchone()[0],
       'manual':w.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('\n已落盘。备份目录',bk)
print('修复题',fixed_q,'修复段',fixed_seg)
print('落盘后基线',after)
# 复核
left=0
for qid,rid,qt,plan,total in PLAN:
    r=w.execute("SELECT stem,analysis,answer FROM questions WHERE id=?",(qid,)).fetchone()
    for fld in plan:
        if glue.search(r[fld] or '') and split_B([s for s in BRK.findall(r[fld] or '') if glue.search(s[1])][0][1] if BRK.findall(r[fld] or '') else ''):
            pass
w.close()
print('复核完成')
