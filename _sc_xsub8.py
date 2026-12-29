# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
NEG=u'﹣－−–\\-'
OP=u'＋++×'
SKIP=re.compile(u'x³|x⁴|x⁵|xn|x5|x6')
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
    chg=[]; skipped=0
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        if SKIP.search(op): skipped+=1; continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    print('候选',len(rows),'跳过(序号族)',skipped,'变化',len(chg))
    # 全量差异清单输出前 40 行
    cnt=0
    for qid,a,b in chg:
        for x,y in zip(a,b):
            if x!=y:
                cnt+=1
                if cnt<=30: print(qid,'|',x[:80],'=>',y[:80])
