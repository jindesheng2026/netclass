import sqlite3, sys, re, json
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
OLD = [731952,731956,731960,731962,731964,731965,731971,731980,731982,731983,731986,731987,731992,731993,732014]
def norm(s):
    return re.sub(r'[\s。，,．.、；;：:（）()\[\]【】"“”\'’]', '', (s or '')).upper()
pairs, conflict, both = [], [], 0
for o in OLD:
    rows = c.execute("""SELECT qo.id oid, qo.answer oa, qn.id nid, qn.answer na, qn.resource_id nrid, qo.stem
        FROM questions qo JOIN question_fp fo ON fo.qid=qo.id
        JOIN question_fp fn ON fn.fp=fo.fp JOIN questions qn ON qn.id=fn.qid
        WHERE qo.resource_id=? AND qn.resource_id BETWEEN 738903 AND 738917""", (o,)).fetchall()
    for r in rows:
        pairs.append(r)
        if r['oa'] and r['na']:
            both += 1
            if norm(r['oa']) != norm(r['na']):
                conflict.append(r)
print('同指纹对:%d  双方都有答案:%d  答案不一致:%d' % (len(pairs), both, len(conflict)))
print('--- 不一致样本（前 12）---')
for r in conflict[:12]:
    print('#%d vs #%d  卷%d' % (r['oid'], r['nid'], r['nrid']))
    print('   题: %s' % (r['stem'] or '').replace('\n',' ')[:50])
    print('   旧: %s' % (r['oa'] or '').replace('\n',' ')[:60])
    print('   新: %s' % (r['na'] or '').replace('\n',' ')[:60])
