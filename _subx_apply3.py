# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
SKIP=re.compile(u'x³|x⁴|x⁵|xn|x5|x6|x7|x8|x12|x11')
SKIP2=re.compile(u'[xy][123][xy][123]')
LEAD=u'[，,；;（(）)【】＝=＋+﹣－−–\\-×•\\*＞＜≥≤≠|\\s]'
def fix(s):
    if not s: return s
    for v in ('x','y'):
        s=re.sub(u'(?<![0-9A-Za-z])%s1(?![0-9A-Za-z])'%v, v+u'₁', s)
        s=re.sub(u'(?<![0-9A-Za-z])%s2(?![0-9A-Za-z])'%v, v+u'₂', s)
        s=re.sub(u'(?<![0-9A-Za-z])%s3(?![0-9A-Za-z])'%v, v+u'₃', s)
    s=re.sub(u'x1x²', u'x₁x₂', s); s=re.sub(u'x²x1', u'x₁x₂', s); s=re.sub(u'y1y²', u'y₁y₂', s)
    for v in ('x','y'):
        s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))%s²(?![0-9A-Za-z＝=])'%v, v+u'₂', s)
        s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))%s²(?=[＝=][0-9√【﹣－−–\\-])'%v, v+u'₂', s)
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options,stem from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1＞%' or options like '%x1＜%'
             or options like '%x1≠%' or options like '%x1﹣%' or options like '%x1-%' or options like '%x1+%'
             or options like '%x1＋%' or options like '%x1×%' or options like '%x1•%' or options like '%x1x%')""").fetchall()
    chg=[];skip=[]
    for qid,op,st in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        if SKIP.search(op) or SKIP2.search(op) or SKIP2.search(st or ''): skip.append(qid); continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    print('候选',len(rows),'跳过',len(skip),'将改',len(chg))
    bad=[(qid,y) for qid,a,b in chg for x,y in zip(a,b) if re.search(u'(?<![0-9A-Za-z₀-₉])[xy][12²]', y)]
    print('仍残留',len(bad)); [print(' !',q,y[:100]) for q,y in bad[:6]]
    for qid,a,b in chg: c.execute('insert into _subx_bak select * from questions where id=?',[qid])
    for qid,a,b in chg: c.execute('update questions set options=? where id=?',[json.dumps(b,ensure_ascii=False),qid])
    c.commit()
    print('已写入',len(chg),'备份总',c.execute('select count(*) from _subx_bak').fetchone()[0])
    csv.field_size_limit(1<<30)
    with open(r'E:\jin\netclass\data\export\下标x1x2修复_第二批_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','改前','改后'])
        for qid,a,b in chg:
            for x,y in zip(a,b):
                if x!=y: wr.writerow([qid,x,y])
    print('台账完成')
