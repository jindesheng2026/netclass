# -*- coding: utf-8 -*-
"""53644 补答案后：重算 answer_count，再看页面「待补答案」实际挂在哪几条"""
import sqlite3, sys, re
sys.path.insert(0, r'E:\jin\netclass')
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB)
cur = con.execute("""SELECT COUNT(*) FROM questions WHERE resource_id=53644
                     AND TRIM(COALESCE(answer,''))<>''""").fetchone()[0]
old = con.execute('SELECT answer_count FROM resources WHERE id=53644').fetchone()[0]
print('answer_count 旧=%s 新=%s' % (old, cur))
if '-w' in sys.argv:
    con.execute('UPDATE resources SET answer_count=? WHERE id=53644', (cur,))
    con.commit()
    print('已更新 resources.answer_count')

import app as A
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2
html = c.get('/paper/53644').get_data(as_text=True)
print('页面统计句:', re.search(r'已解析[^<]*', html).group(0))
# 「待补答案」出现位置的上下文，反查 seq
pos = [m.start() for m in re.finditer('待补答案', html)]
print('「待补答案」出现', len(pos), '次')
for p in pos[:4]:
    print('  ...', html[max(0, p - 120):p + 30].replace('\n', ' ')[-140:])
# 4 条补答案题在页面里的样子：按题干文本定位
for r in con.execute("""SELECT seq, answer, substr(stem,1,18) s FROM questions
                        WHERE resource_id=53644 AND seq IN (51,126,207,238)"""):
    print('  seq%-4d ans=%-6r stem=%r' % (r[0], r[1], r[2]))
