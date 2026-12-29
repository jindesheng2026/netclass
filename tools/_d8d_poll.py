import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
NEW = ','.join(str(x) for x in range(738903, 738918))
print('--- 15 卷内 answer 含“页” ---')
for r in c.execute("""SELECT id, resource_id, answer FROM questions WHERE resource_id IN (%s)
                      AND (answer LIKE '%% 页%%' OR answer LIKE '%%页')""" % NEW):
    print(' #%d 卷%d  %r' % (r['id'], r['resource_id'], r['answer']))
print('--- 15 卷内 answer 含【IMG: ---')
for r in c.execute("""SELECT id, resource_id, answer FROM questions WHERE resource_id IN (%s) AND answer LIKE '%%【IMG%%'""" % NEW):
    print(' #%d 卷%d  %r' % (r['id'], r['resource_id'], r['answer'][:110]))
print('--- 15 卷内 answer 为空但 has_answer=1（不一致）---')
n = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id IN (%s) AND has_answer=1 AND (answer IS NULL OR answer='')" % NEW).fetchone()[0]
print(n)
print('--- 15 卷内 stem 含【IMG/页脚 ---')
n2 = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id IN (%s) AND (stem LIKE '%%【IMG%%' OR stem LIKE '%% 页%%')" % NEW).fetchone()[0]
print('stem 污染:', n2)
