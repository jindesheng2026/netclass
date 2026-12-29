import sys, os, sqlite3, json
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import pick_rules
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
w=' AND '.join(pick_rules.QUERY_WHERE)
for subj in ('数学','物理','化学','语文','英语'):
    n=cur.execute("select count(*) from questions q join resources r on r.id=q.resource_id where %s and r.subject=? and q.has_answer=1" % w, (subj,)).fetchone()[0]
    print('组卷可用(带答案) %s %d 题' % (subj, n))
rows=cur.execute("select q.id,substr(q.stem,1,40),q.answer from questions q join resources r on r.id=q.resource_id where %s and r.subject='化学' limit 3" % w).fetchall()
for r in rows: print('   样例', r[0], r[1].replace('\n',' '), '| ans', r[2])
