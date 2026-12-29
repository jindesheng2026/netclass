# -*- coding: utf-8 -*-
"""fix_a1_big.py —— 汇编类大卷（>60 题）分值统一为 1 分/题，避免总分爆炸"""
import sqlite3, sys
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
APPLY = '--apply' in sys.argv
rows = c.execute("""select resource_id, count(*) n from questions
                    where pickable=1 group by resource_id having n > 60""").fetchall()
print('题数 >60 的卷：%d 卷，共 %d 题' % (len(rows), sum(r[1] for r in rows)))
if not APPLY:
    print('dry-run，未改动。加 --apply 执行。')
    sys.exit()
n = 0
for rid, cnt in rows:
    cur = c.execute('update questions set score=1 where resource_id=? and pickable=1', (rid,))
    n += cur.rowcount
c.commit()
print('已把 %d 题分值改为 1' % n)
# 复算这些卷的 quality 由站点自行重算，这里只打印抽 20 题的总分
for rid, cnt in rows[:3]:
    s = c.execute('select sum(score) from (select score from questions where resource_id=? and pickable=1 limit 20)', (rid,)).fetchone()[0]
    print('  卷%d 抽20题总分=%s' % (rid, s))
c.close()
