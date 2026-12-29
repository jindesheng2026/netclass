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
    chg=[]; skipped=[]; done=[]
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        if SKIP.search(op): skipped.append(qid); continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    ids=[q for q,_,_ in chg]
    # 备份
    c.execute('delete from _subx_bak')
    for q in ids:
        c.execute('insert into _subx_bak select * from questions where id=?',[q])
    print('备份',c.execute('select count(*) from _subx_bak').fetchone()[0])
    # 写
    for qid,a,b in chg:
        c.execute('update questions set options=? where id=?',[json.dumps(b,ensure_ascii=False),qid])
    c.commit()
    print('改动',len(chg),'题；跳过序号族',len(skipped))
    # 台账
    csv.field_size_limit(1<<30)
    with open(r'E:\jin\netclass\data\export\下标x1x2修复_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','改前','改后'])
        for qid,a,b in chg:
            for x,y in zip(a,b):
                if x!=y: wr.writerow([qid,x,y])
    # 抽查
    import random
    for qid in random.sample(ids,min(8,len(ids))):
        print('---',qid, c.execute('select options from questions where id=?',[qid]).fetchone()[0][:150])
