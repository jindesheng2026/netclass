# -*- coding: utf-8 -*-
import os, sys, sqlite3, re
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
def k(s): return re.sub(r'\s+', '', s or '')[:25]
for rid in [14693, 14730, 14697, 14665]:
    res = c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone()
    qs = P.parse_resource(dict(res))[1] or []
    print(u'\n=== 卷%d  新解析 %d 题' % (rid, len(qs)))
    old = {r['seq']: r for r in c.execute("SELECT seq,stem,answer,has_answer FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq", (rid,))}
    print(u'库内 %d 题' % len(old))
    ns = {q.get('seq'): q for q in qs}
    for s in sorted(set(list(old) + list(ns)))[:6]:
        o = old.get(s); n = ns.get(s)
        print(u' seq%-3s 旧[%s] ans=%s  |  新[%s] ans=%s' % (
            s, (o['stem'] if o else u'-')[:28], (o['answer'] if o else u''), (n.get('stem') if n else u'-')[:28], (n.get('answer') if n else u'')))
