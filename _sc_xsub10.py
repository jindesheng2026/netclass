# -*- coding: utf-8 -*-
import sys, re, json
sys.path.insert(0,r'E:\jin\netclass')
import db
SKIP=re.compile(u'x³|x⁴|x⁵|xn|x5|x6|x7|x8|x12|x11')
LEAD=u'[，,；;（(）)【】＝=＋+﹣－−–\\-×•\\*＞＜≥≤≠|\\s]'
def fix(s):
    if not s: return s
    for v,sub in (('x',u'₁₂₃'),('y',u'₁₂₃')):
        s=re.sub(u'(?<![0-9A-Za-z])%s1(?![0-9A-Za-z])'%v, v+u'₁', s)
        s=re.sub(u'(?<![0-9A-Za-z])%s2(?![0-9A-Za-z])'%v, v+u'₂', s)
        s=re.sub(u'(?<![0-9A-Za-z])%s3(?![0-9A-Za-z])'%v, v+u'₃', s)
    # 乘积形态 x1x² / x²x1
    s=re.sub(u'x1[x²]', u'x₁x₂', s)
    s=re.sub(u'x²x1', u'x₁x₂', s)
    s=re.sub(u'y1[y²]', u'y₁y₂', s)
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))x²(?![0-9A-Za-z＝=])', u'x₂', s)
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))x²(?=[＝=][0-9√【﹣－−–\\-])', u'x₂', s)
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))y²(?![0-9A-Za-z＝=])', u'y₂', s)
    s=re.sub(u'(?:(?<=^)|(?<=' + LEAD + u'))y²(?=[＝=][0-9√【﹣－−–\\-])', u'y₂', s)
    return s
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("""select id,options from questions where pickable=1
        and (options like '%x1＝%' or options like '%x1=%' or options like '%x1＞%' or options like '%x1＜%'
             or options like '%x1≠%' or options like '%x1﹣%' or options like '%x1-%' or options like '%x1+%'
             or options like '%x1＋%' or options like '%x1×%' or options like '%x1•%' or options like '%x1x%')""").fetchall()
    chg=[];skip=[]
    for qid,op in rows:
        try: arr=json.loads(op) if op else []
        except Exception: continue
        if not isinstance(arr,list): continue
        if SKIP.search(op): skip.append(qid); continue
        new=[fix(x) if isinstance(x,str) else x for x in arr]
        if new!=arr: chg.append((qid,arr,new))
    print('候选',len(rows),'跳过',len(skip),'将改',len(chg))
    bad=[]
    for qid,a,b in chg:
        for x,y in zip(a,b):
            if re.search(u'(?<![0-9A-Za-z₀-₉])[xy][12²]', y): bad.append((qid,y)); break
    print('仍残留',len(bad))
    for qid,y in bad[:8]: print(' !',qid,y[:110])
    tot=0
    for qid,a,b in chg:
        for x,y in zip(a,b):
            if x!=y:
                tot+=1
                if tot<=16: print(qid,'|',x[:85],'=>',y[:85])
