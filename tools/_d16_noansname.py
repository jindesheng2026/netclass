# -*- coding: utf-8 -*-
import sqlite3, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
rows = c.execute("select name, parse_msg from resources where path like ? and parse_status='noanswer'", (PAT,)).fetchall()
K = re.compile(u'答案|解析|详解|教师')
n_ans = sum(1 for r in rows if K.search(r[0] or ''))
tot_q = 0
for n, msg in rows:
    m = re.search(u'卷面\\s*(\\d+)\\s*题', msg or '')
    if m:
        tot_q += int(m.group(1))
print('noanswer %d 卷 / 卷面约 %d 题' % (len(rows), tot_q))
print('卷名带「答案/解析/教师」字样 %d 卷（%.0f%%）→ 可能真丢答案' % (n_ans, 100.0 * n_ans / max(len(rows), 1)))
print('卷名无答案字样 %d 卷（%.0f%%）→ 学生版/无答案，属合理不写' % (len(rows) - n_ans, 100.0 * (len(rows) - n_ans) / max(len(rows), 1)))
