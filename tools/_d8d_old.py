import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
bk = json.load(open(r'E:\jin\netclass\data\backup\D8D_入库_20261209_221528.json', encoding='utf-8'))['rows']
OLD = [731952,731956,731960,731962,731964,731965,731971,731980,731982,731983,731986,731987,731992,731993,732014]
print('%-7s %-32s %4s %4s %4s %6s' % ('旧rid','旧卷名','题','答案','可抽','答案覆盖'))
for o in OLD:
    r = c.execute('SELECT name,question_count,answer_count FROM resources WHERE id=?', (o,)).fetchone()
    q = c.execute('SELECT COUNT(*),SUM(has_answer),SUM(pickable) FROM questions WHERE resource_id=?', (o,)).fetchone()
    print('%-7d %-32s %4d %4d %4d %5.1f%%' % (o, r['name'][:32], q[0], q[1] or 0, q[2] or 0, 100.0*(q[1] or 0)/max(q[0],1)))
print('--- 旧卷里“无答案但新卷有答案”的同指纹题 ---')
tot = 0
for o in OLD:
    n = c.execute("""SELECT COUNT(DISTINCT qo.id) FROM questions qo
        JOIN question_fp fo ON fo.qid=qo.id
        JOIN question_fp fn ON fn.fp=fo.fp
        JOIN questions qn ON qn.id=fn.qid
        WHERE qo.resource_id=? AND qo.has_answer=0 AND qn.resource_id BETWEEN 738903 AND 738917 AND qn.has_answer=1""", (o,)).fetchone()[0]
    print(' %d -> %d 条' % (o, n)); tot += n
print('合计可回灌答案:', tot)
