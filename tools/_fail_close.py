# -*- coding: utf-8 -*-
"""32 卷 failed 定性收口（只改卷状态，不动题——这些卷本来 0 题）
4 卷有「答案」但都是图片/略/调查作业，逐题看过，不入库（宁缺勿错）
"""
import os, sys, json, sqlite3
from datetime import datetime
os.chdir(r"E:\jin\netclass")

# 解析器盲区：文本够但切不出题，留 failed 等修解析器
KEEP_FAILED = {58344: '解析器切不出题：2016 高考文科真题（解析版），1.0 万字 0 题',
               58346: '解析器切不出题：2016 高考理科真题（解析版），1.0 万字 0 题'}
WHY = {
    11583: '小卷 1 题：题干混入无关说明、答案被图片串污染，不入库',
    34708: '小卷 2 题：题干是空表格、答案全是图片，不入库',
    41678: '小卷 2 题：调查作业，非题目',
    46588: '小卷 1 题：整页练习糊成一题、答案「略」，不入库',
}

conn = sqlite3.connect(r"data/app.db", timeout=90)
conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT id, parse_status, parse_msg FROM resources WHERE parse_status='failed'").fetchall()
print('当前 failed', len(rows))

bak = []
to_noanswer = []
for r in rows:
    rid = r['id']
    if rid in KEEP_FAILED:
        to_noanswer = to_noanswer
        conn.execute("UPDATE resources SET parse_msg=? WHERE id=?", (KEEP_FAILED[rid], rid))
        bak.append({'id': rid, 'old': 'failed', 'new': 'failed', 'msg': KEEP_FAILED[rid]})
        continue
    n = conn.execute("SELECT COUNT(*) n FROM questions WHERE resource_id=?", (rid,)).fetchone()['n']
    if n:
        print('  跳过（有题）卷', rid, n)
        continue
    why = WHY.get(rid, '小卷（卷面只切出 1~2 题），0 题带答案：按「先确认有答案才入库」只登记不写题')
    msg = why + '；原 failed：' + (r['parse_msg'] or '')
    conn.execute("UPDATE resources SET parse_status='noanswer', question_count=0, answer_count=0, parse_msg=? WHERE id=?", (msg, rid))
    bak.append({'id': rid, 'old': 'failed', 'new': 'noanswer', 'msg': msg})
    to_noanswer.append(rid)
conn.commit()

ts = datetime.now().strftime('%Y%m%d_%H%M%S')
p = r"data\backup\failed收口_%s.json" % ts
json.dump(bak, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('转 noanswer', len(to_noanswer), '留 failed', len(KEEP_FAILED), '备份', p)

for r in conn.execute("SELECT parse_status s, COUNT(*) n FROM resources GROUP BY parse_status ORDER BY n DESC"):
    print('  %-9s %6d' % (r['s'], r['n']))
