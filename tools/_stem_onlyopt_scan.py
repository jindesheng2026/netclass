# -*- coding: utf-8 -*-
"""扫「题干整段就是 A./B./C./D.，原题干丢了」的题（题干只剩选项）"""
import sqlite3, re, sys, os, json, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
sql = ("SELECT q.id,q.resource_id,q.stem,q.pickable,r.subject,r.grade FROM questions q "
       "LEFT JOIN resources r ON r.id=q.resource_id "
       "WHERE q.stem IS NOT NULL AND (q.stem LIKE 'A.%' OR q.stem LIKE 'A、%' OR q.stem LIKE 'A．%' "
       "OR q.stem LIKE '%\nA.%' OR q.stem LIKE '%\nA、%' OR q.stem LIKE '%\nA．%')")
rows = con.execute(sql).fetchall()
print('候选', len(rows))
RE = re.compile(r'^\s*A\s*[.．、]\s*([^\n]*)\n\s*B\s*[.．、]\s*([^\n]*)\n\s*C\s*[.．、]\s*([^\n]*)\n\s*D\s*[.．、]\s*([^\n]*)', re.M)
hit = []
for r in rows:
    st = r['stem'] or ''
    m = RE.search(st)
    if not m:
        continue
    head = st[:m.start()].strip()
    # 题干只剩选项：A 段之前没有任何实质文字（允许仅题号/括号/空格）
    if len(re.sub(r'[\s\d\.、（）()题]', '', head)) <= 2:
        hit.append(dict(id=r['id'], rid=r['resource_id'], subj=r['subject'], grade=r['grade'],
                        pickable=r['pickable'], stem=st[:70].replace('\n', ' / ')))
print('命中（题干只剩选项）', len(hit), ' 其中在池', sum(1 for h in hit if h['pickable']))
subj = {}
for h in hit:
    subj[h['subj']] = subj.get(h['subj'], 0) + 1
print('按学科', subj)
out = os.path.join(r'E:\jin\netclass\data\export', 'R09_题干只剩选项_%s.csv' % time.strftime('%Y%m%d'))
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    f.write('qid,resource_id,subject,grade,pickable,stem_head\n')
    for h in hit:
        f.write('%d,%s,%s,%s,%d,"%s"\n' % (h['id'], h['rid'], h['subj'] or '', h['grade'] or '',
                                           h['pickable'], h['stem'].replace('"', '""')))
print('写出', out)
