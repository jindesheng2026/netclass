# -*- coding: utf-8 -*-
"""答案疑错配：字段级降级（不是卷级重解析）
把「对错符号 / 多裸数」错误答案清空、置 has_answer=0、标待补，前台就不会显示错答案。
只动已回原卷核实的条目；每条落库前整卷备份 _ansfix_<rid>_bak。
用法： python _e10_fix.py           干跑
       python _e10_fix.py --apply   落库
"""
import json
import os
import sqlite3
import sys
import time

sys.path.insert(0, '.')
import config

APPLY = '--apply' in sys.argv
SRC = r'data\export\答案错配_核对_20261215.json'
data = json.load(open(SRC, encoding='utf-8'))
targets = data['c1'] + data['c2']
print('待处置 %d 条（已回原卷核实板块非判断题）' % len(targets))

c = sqlite3.connect(config.DB_PATH, timeout=30)
c.execute('PRAGMA busy_timeout=900000')
now = time.strftime('%Y-%m-%d %H:%M:%S')
by_rid = {}
for t in targets:
    by_rid.setdefault(t['rid'], []).append(t)

done = skipped = 0
for rid, items in by_rid.items():
    bak = '_ansfix_%d_bak' % rid
    if APPLY:
        c.execute('DROP TABLE IF EXISTS %s' % bak)
        c.execute('CREATE TABLE %s AS SELECT * FROM questions WHERE resource_id=%d' % (bak, rid))
    for t in items:
        row = c.execute('SELECT answer FROM questions WHERE id=?', (t['qid'],)).fetchone()
        if not row or (row[0] or '').strip() != (t['ans'] or '').strip():
            skipped += 1          # 期间被别处改过，不硬覆盖
            continue
        if APPLY:
            c.execute("UPDATE questions SET answer='', has_answer=0, txt_bad=0, txt_reason=? "
                      "WHERE id=?", ('答案疑错配（原值 %s），待补' % (t['ans'] or '')[:20], t['qid']))
        done += 1

if APPLY:
    c.commit()
c.close()
print('%s：处置 %d 条，跳过 %d 条（值已变），涉及 %d 卷'
      % ('已落库' if APPLY else '干跑', done, skipped, len(by_rid)))
if APPLY:
    json.dump({'applied': done, 'skipped': skipped,
               'rids': sorted(by_rid), 'at': now},
              open(r'data\export\答案疑错配_处置台账_20261215.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('台账已写 data\\export\\答案疑错配_处置台账_20261215.json')
