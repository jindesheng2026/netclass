# -*- coding: utf-8 -*-
import sys, re, os
sys.path.insert(0,r'E:\jin\netclass')
import db
from collections import Counter
OK=re.compile(u'【IMG:([^】\\n]{1,160})】')
EXT=re.compile(u'.(png|jpe?g|gif|bmp|wmf|emf)$', re.I)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    tails=[]  # (qid, rid, field, 残缺串)
    for qid,rid,st,op,an,anl in c.execute("select q.id,q.resource_id,q.stem,q.options,q.answer,q.analysis from questions q where q.pickable=1"):
        for f,lab in ((st,'stem'),(op,'options'),(an,'answer'),(anl,'analysis')):
            if not f or u'【IMG:' not in f: continue
            # 逐个标记取「标记后到下一个 】 或换行 的内容」
            for m in re.finditer(u'【IMG:', f):
                seg=f[m.start():m.start()+160]
                mm=OK.match(seg)
                if mm: continue
                # 断头：取到换行或 160 字符
                body=seg[6:]
                cut=re.split(u'】|\\n', body)[0]
                tails.append((qid,rid,lab,cut[:90]))
    print('断头总数',len(tails))
    A=[t for t in tails if EXT.search(t[3])]
    B=[t for t in tails if not EXT.search(t[3])]
    print('A 扩展名齐全只缺】:',len(A))
    print('B 文件名被切:',len(B))
    print()
    print('B 前 12:')
    for t in B[:12]: print('  ',t[0],'rid',t[1],t[2],repr(t[3]))
    print()
    print('B 尾部字符分布:',Counter(t[3][-1] if t[3] else '' for t in B).most_common(8))
