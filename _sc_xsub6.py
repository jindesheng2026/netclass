# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
NEG=u'﹣－−–\\-'
OP=u'＋＋++×*'
def fix(s):
    if not s: return s
    s=re.sub(u'(?<![0-9A-Za-z])x1([' + NEG + u'+])x²', u'x₁\\1x₂', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²([' + NEG + u'+])x1', u'x₂\\1x₁', s)
    s=re.sub(u'(?<![0-9A-Za-z])x1([' + NEG + OP + u'，,；;\\s])', u'x₁\\1', s)
    s=re.sub(u'(?<![0-9A-Za-z])x2([' + NEG + OP + u'，,；;\\s])', u'x₂\\1', s)
    s=re.sub(u'x₁[' + NEG + OP + u']x₂[' + NEG + OP + u']', lambda m: m.group(0), s)
    s=re.sub(u'(?<![0-9A-Za-z])x²(?=[＝=][' + NEG + u']?[0-9√【])', u'x₂', s)
    return s
# 注意：最后一条会把 x²＝x 之类排除（等号后是 x）

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1﹣%' or options like '%x1-%' or options like '%x1+%' or options like '%x1＋%' or options like '%x1×%')""").fetchall()
    chg=[]
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    print('候选',len(rows),'变化',len(chg))
    for qid,a,b in chg[:3]: print(qid, a[0],'->',b[0])
    for qid,a,b in chg:
        if qid==2158802: print('2158802:',a,'->',b)
