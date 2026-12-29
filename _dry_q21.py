# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
PUNC=u'。，、；：！？．.,;:!?（）()“”"\''
def norm(s):
    s=(s or '').strip()
    while s and s[-1] in PUNC: s=s[:-1]
    while s and s[0] in PUNC: s=s[1:]
    return s.strip()
LEAD=re.compile(u'(为|是|＝|=|：|:|得)\\s*$|_\\s*$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    can_fix=[]; only_block=[]
    for qid,st,an in c.execute("select id,stem,answer from questions where pickable=1 and answer is not null and answer!=''"):
        av=norm(an)
        if not av or len(av)>10 or u'、' in av or u'，' in av or u',' in av: continue
        if not re.search(u'[\\d\\u4e00-\\u9fff]', av): continue
        s=(st or '').rstrip()
        if not s: continue
        tail=av
        idx=s.rfind(tail)
        if idx<0 or idx+len(tail)>=len(s)+1: continue
        after=s[idx+len(tail):]
        if after and after[0] not in PUNC: continue
        if idx==0: continue
        if s[idx-1] not in u' \u3000\t': continue
        pre=s[:idx-1]
        if not LEAD.search(pre): continue
        # 剔除陈述语
        if re.search(u'(都是|均是|也是|全是)\\s*$', pre): continue
        if re.search(u'(可能|应该|大约)', s): continue
        row=[qid,av,s[-70:]]
        if norm(av)==norm(av): can_fix.append(row)
    print('判据命中（可补档候选）',len(can_fix))
    for r in can_fix[:12]: print(r[0],'|',r[1],'|',r[2].replace('\n','⏎'))
    with open(r'E:\jin\netclass\data\export\题干黏答案_可补档候选_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','答案值','题干尾部']); wr.writerows(can_fix)
