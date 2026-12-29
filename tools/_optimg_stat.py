# -*- coding: utf-8 -*-
import csv, sqlite3, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\_optimg_audit_20261206.csv", encoding='utf-8-sig')))
print("坏引用", len(rows))
print("按字段", collections.Counter(r['field'] for r in rows))
print("按类型×字段", collections.Counter((r['field'], r['kind']) for r in rows))
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
qids = sorted({int(r['qid']) for r in rows})
ph = ','.join('?'*len(qids))
c = collections.Counter()
for v, in con.execute("select pickable from questions where id in (%s)" % ph, qids):
    c[v] += 1
print("508 题 pickable 分布", dict(c))
# options 里有坏引用的题
oq = sorted({int(r['qid']) for r in rows if r['field'] == 'options'})
print("options 坏引用题号", oq)
con.close()
