# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
END=u'。．.！!？?；;：:）)」』】>…～-'
SCI=re.compile(u'答案为|的值为|坐标为|大值为|小值为|值为|是|为|得|则|即|解|答|求|设|令|由|若|中')
BAD=re.compile(u'^【解答】[解答][。．.]?$|【解答】解$|析解答$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    led=[]
    for qid,anl,ans,rid,seq in c.execute("select q.id,q.analysis,q.answer,q.resource_id,q.seq from questions q where q.pickable=1 and length(coalesce(analysis,''))>=20"):
        s=anl.rstrip()
        if not s or s[-1] in END: continue
        if chr(10) in s[-3:] or s.endswith(u'页'): continue
        bad = bool(BAD.search(s))
        hang = bool(SCI.search(s[-12:]))
        if not (bad or hang): continue
        led.append([qid,rid,seq,'残标' if bad else '悬垂',len(s),s[-30:].replace(chr(10),'~'),(ans or '')[:30].replace(chr(10),'~')])
    print('清单',len(led),'| 残标',sum(1 for x in led if x[3]=='残标'),'| 悬垂',sum(1 for x in led if x[3]=='悬垂'))
    with open(r'E:\jin\netclass\data\export\解析末尾残缺_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','题序','类型','解析长','末30字','答案前30']); wr.writerows(led)
    print('已写')
    # 残标 44 题的完整形态
    for x in led[:6]: pass
    for qid,anl in c.execute("select id,analysis from questions where pickable=1 and analysis like '%【解答】解' or analysis like '%【解答】答'"):
        pass
