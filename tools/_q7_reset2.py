# -*- coding: utf-8 -*-
"""把 noanswer 卷重置为 pending，用修好的答案区规范化重跑一轮"""
import sqlite3, os, sys, csv
ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
rows = c.execute("select id,name,path,ext,size from resources where path like ? and parse_status='noanswer'", (PAT,)).fetchall()
print('noanswer 卷 %d' % len(rows))
if not RUN:
    sys.exit(0)
c.execute("update resources set parse_status='pending', question_count=0, answer_count=0, parse_msg=NULL where path like ? and parse_status='noanswer'", (PAT,))
c.commit()
out = os.path.join(ROOT, 'data', 'Q7第二轮noanswer_20261210.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh); w.writerow(['id', 'name', 'path', 'ext', 'size'])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4] or 0])
print('清单 -> %s' % out)
