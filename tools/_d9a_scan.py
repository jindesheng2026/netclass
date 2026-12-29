import sqlite3, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
EXPR = "(length(stem)-length(replace(stem,'【IMG:','')))/6"
for thr in (5, 8, 12, 20):
    n = c.execute("SELECT COUNT(*) FROM questions WHERE %s>=%d" % (EXPR, thr)).fetchone()[0]
    print('题干图数 >= %2d : %7d 题' % (thr, n))
print('\n--- 图数>=8 的卷 TOP20 ---')
rows = c.execute("""SELECT resource_id rid, COUNT(*) nq, MAX(%s) mx FROM questions
                    WHERE %s>=8 GROUP BY resource_id ORDER BY nq DESC LIMIT 20""" % (EXPR, EXPR)).fetchall()
tot_v = c.execute("SELECT COUNT(DISTINCT resource_id) FROM questions WHERE %s>=8" % EXPR).fetchone()[0]
print('卷数合计:', tot_v)
for r in rows:
    m = c.execute('SELECT name,ext,parse_status,question_count FROM resources WHERE id=?', (r['rid'],)).fetchone()
    print(' %-7d %-42s %-6s 题%3d 最高%4d图' % (r['rid'], (m['name'] if m else '?')[:42], (m['ext'] if m else '?'), r['nq'], r['mx']))
print('\n--- 图数>=8 的题，按卷的扩展名分布 ---')
ex = collections.Counter()
for r in c.execute("SELECT DISTINCT q.resource_id, r.ext FROM questions q JOIN resources r ON r.id=q.resource_id WHERE %s>=8" % EXPR):
    ex[r['ext']] += 1
print(sorted(ex.items(), key=lambda x: -x[1]))
