# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
print('has_answer=1 且 answer 空 的题型分布:')
for r in con.execute("""SELECT qtype, COUNT(*) c FROM questions
                        WHERE has_answer=1 AND (answer IS NULL OR TRIM(answer)='')
                        GROUP BY qtype ORDER BY c DESC"""):
    print('  %-8s %d' % (r[0], r[1]))
print('\n非 solve 样本:')
for r in con.execute("""SELECT id, resource_id, qtype, substr(COALESCE(analysis,''),1,50)
                        FROM questions WHERE has_answer=1 AND (answer IS NULL OR TRIM(answer)='')
                        AND qtype<>'solve' LIMIT 6"""):
    print('  id%-8d rid%-7d %-6s an=%r' % (r[0], r[1], r[2], r[3]))
print('\n池内 解析非空 且 答案空 的题型分布（可否从解析回填）:')
for r in con.execute("""SELECT qtype, COUNT(*) c FROM questions
                        WHERE pickable=1 AND (answer IS NULL OR TRIM(answer)='')
                        AND TRIM(COALESCE(analysis,''))<>'' GROUP BY qtype ORDER BY c DESC"""):
    print('  %-8s %d' % (r[0], r[1]))
