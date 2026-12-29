import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
r=cur.execute("""select q.id,q.resource_id,r.name,r.path,r.ext,r.stage,r.grade,r.subject,r.edition,r.category,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.pickable,q.cond_bad,q.cond_reason,q.has_answer,r.question_count from questions q join resources r on r.id=q.resource_id where q.id=?""",(1961555,)).fetchone()
if not r: print('不存在'); raise SystemExit
cols='id res name path ext stage grade subject edition cat seq qtype stem options answer analysis images pickable cond_bad cond_reason has_answer qn'.split()
for k,v in zip(cols,r): print(k,'=',repr(v)[:520])
