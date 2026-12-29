# -*- coding: utf-8 -*-
"""R07 建判据前先量规模：尾部悬空括号 + 没有选项，到底还剩多少。"""
import os, sys, re, sqlite3
os.chdir(r'E:\jin\netclass')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
DB = r'E:\jin\netclass\data\app.db'

IMG = re.compile(u'【IMG:[^】]*】')
TAIL = re.compile(u'(（\\s*）|\\(\\s*\\)|（\\s*　\\s*）)\\s*[．.。]?\\s*$')
SEL = re.compile(u'下列|选择|正确|错误|属于|填入|应填|是（|的是')

n_all = c.execute("SELECT COUNT(*) n FROM questions WHERE stem LIKE '%（）' OR stem LIKE '%（　）' OR stem LIKE '%()'").fetchone()['n']
print('粗筛（含（）字样）', n_all)

rows = c.execute("""SELECT id,resource_id,stem,options,qtype,pickable FROM questions
                    WHERE (stem LIKE '%（）' OR stem LIKE '%（　）' OR stem LIKE '%（　）' OR stem LIKE '%()')
                      AND (options IS NULL OR options='' OR options='[]')
                    LIMIT 20000""").fetchall()
print('粗筛+无选项 前 20000 取样', len(rows))

hit = []
for r in rows:
    s = (r['stem'] or '').rstrip()
    s = re.sub(u'[．.。；;：:、\\s]+$', '', s)
    m = TAIL.search(s)
    if not m:
        continue
    head = s[:m.start()]
    if len(re.sub(u'\\s', '', IMG.sub('', head))) < 6:
        continue
    hit.append(r)
print('尾部悬空括号命中', len(hit))
for r in hit[:12]:
    print(' #%d rid=%d pick=%d %s' % (r['id'], r['resource_id'], r['pickable'],
                                     re.sub(u'\\s+', ' ', (r['stem'] or ''))[-70:]))
print('全部在池?', sum(1 for r in hit if r['pickable']))
