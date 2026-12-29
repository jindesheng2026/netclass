import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
q = c.execute('SELECT * FROM questions WHERE id=13577').fetchone()
if not q:
    print('no question 13577'); sys.exit()
d = dict(q)
for k, v in d.items():
    s = repr(v)
    print('%-14s %s' % (k, s if len(s) < 400 else s[:400] + ' …'))
r = c.execute('SELECT id,name,path,parse_status,question_count,answer_count,quality,dup_of FROM resources WHERE id=?', (d['resource_id'],)).fetchone()
print('\n=== 所属卷 ===')
for k in r.keys(): print('%-14s %r' % (k, r[k]))
