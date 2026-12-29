import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
print('--- 224 条 pickable=0 的分类 ---')
for r in c.execute("""SELECT has_answer, (SELECT COUNT(*) FROM question_fp f WHERE f.qid=q.id) hasfp, COUNT(*) n
                      FROM questions q WHERE resource_id BETWEEN 738903 AND 738917 AND pickable=0
                      GROUP BY 1,2"""):
    print('has_answer=%s 有指纹=%s -> %d 条' % (r['has_answer'], r['hasfp'], r['n']))
print('--- 抽样 6 条，找库内同指纹题 ---')
for r in c.execute("""SELECT id, resource_id, seq, stem FROM questions WHERE resource_id BETWEEN 738903 AND 738917
                      AND pickable=0 AND has_answer=1 LIMIT 6"""):
    s = (r['stem'] or '').replace('\n', ' ')[:34]
    hits = c.execute("""SELECT q.id, q.resource_id, q.has_answer, r.name FROM questions q
                        JOIN question_fp f ON f.qid=q.id JOIN resources r ON r.id=q.resource_id
                        WHERE f.fp=(SELECT fp FROM question_fp WHERE qid=? LIMIT 1) AND q.id<>? LIMIT 3""",
                     (r['id'], r['id'])).fetchall()
    print('#%-8d %-7s %s' % (r['id'], str(r['resource_id']), s))
    for h in hits:
        print('     ↔ %-8d 卷%-6s ans=%s %s' % (h['id'], h['resource_id'], h['has_answer'], (h['name'] or '')[:34]))
