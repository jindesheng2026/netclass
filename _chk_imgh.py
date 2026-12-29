# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    print('=== 补后抽查 ===')
    for qid in (91639,177246,124398):
        r=c.execute('select analysis from questions where id=?',(qid,)).fetchone()
        a=r[0] or ''
        for m in list(OK.finditer(a))[:6]:
            print('  #%d'%qid,'|',repr(m.group(0)))
        print()
    print('=== 残留 730 处形态 ===')
    tails=[]
    for qid,rid,st,op,an,anl in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            if f.count(u'【IMG:')==len(OK.findall(f)): continue
            for m in re.finditer(u'【IMG:', f):
                seg=f[m.start():m.start()+140]
                if OK.match(seg): continue
                tails.append((qid,rid,lab,re.split(u'】|\\n',seg[5:])[0][:60]))
    from collections import Counter
    print('条数',len(tails))
    for t in tails[:10]: print('  ',t[0],'rid',t[1],repr(t[3]))
    print('尾部字符:',Counter((t[3][-1] if t[3] else '') for t in tails).most_common(6))
