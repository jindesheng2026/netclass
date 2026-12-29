# -*- coding: utf-8 -*-
import sys, json, sqlite3, collections
sys.path.insert(0, r"E:\jin\netclass")
import mark_opts_bad as M
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
c = collections.Counter(); subj = collections.Counter(); rows=[]
for r in con.execute("""select q.id,q.qtype,q.stem,q.answer,q.options,q.has_answer,r.subject s, r.name nm
    from questions q join resources r on r.id=q.resource_id where coalesce(q.opts_bad,0)=1"""):
    d = dict(r); rs = M.check(d) or ['其他原因']
    for x in rs: c[x] += 1
    subj[d['s']] += 1
    rows.append((d['id'], '+'.join(rs), d['s'], (d['options'] or '')[:70], d['answer']))
print("opts_bad=1 共 %d 道" % len(rows))
print("按原因：", dict(c.most_common()))
print("按学科：", dict(subj.most_common(8)))
print("\n样例 8 道：")
for x in rows[:8]: print("  #%s [%s] %s | 选项:%s | 答案:%s" % x)
con.close()
