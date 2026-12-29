# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
NEG=u'﹣－−–\\-'
OP=u'＋++×'
def fix(s):
    if not s: return s
    s=re.sub(u'(?<![0-9A-Za-z])x1([' + NEG + u'+])x²', u'x₁\\1x₂', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²([' + NEG + u'+])x1', u'x₂\\1x₁', s)
    CLS=u'＝=，,；;\\s' + NEG + OP
    s=re.sub(u'(?<![0-9A-Za-z])x1([' + CLS + u'])', u'x₁\\1', s)
    s=re.sub(u'(?<![0-9A-Za-z])x2([' + CLS + u'])', u'x₂\\1', s)
    s=re.sub(u'(?<![0-9A-Za-z])x²(?=[＝=][' + NEG + u']?[0-9√【])', u'x₂', s)
    return s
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
    for qid,a,b in chg[:4]:
        print('==',qid)
        for x,y in zip(a,b):
            if x!=y: print('  -',x); print('  +',y)
    for qid,a,b in chg:
        if qid==2158802: print('2158802:',a,'->',b)
    # 台账
    csv.field_size_limit(1<<30)
    with open(r'E:\jin\netclass\data\export\下标x1x2修复_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','改前','改后'])
        for qid,a,b in chg:
            for x,y in zip(a,b):
                if x!=y: wr.writerow([qid,x,y])
    print('台账已写', len(chg))
