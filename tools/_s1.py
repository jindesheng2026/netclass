import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; c.row_factory=sqlite3.Row; cur=c.cursor()
q=cur.execute("""select q.*, r.name rname, r.stage, r.grade, r.subject, r.edition, r.path
 from questions q join resources r on r.id=q.resource_id where q.id=1948366""").fetchone()
if not q: print('not found'); raise SystemExit
for k in ['id','resource_id','seq','qtype','stem','options','answer','analysis','images','pickable','opts_bad','cond_bad']:
    print(f'--{k}--'); print(q[k])
print('--卷--', q['rname'], q['grade'], q['subject'], q['edition']); print(q['path'])
