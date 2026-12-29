# -*- coding: utf-8 -*-
import sqlite3, os, collections, re
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row
print('卷 ext 分布：', dict(c.execute("SELECT ext, COUNT(*) FROM resources GROUP BY ext").fetchall()))
print('卷总数：', c.execute("SELECT COUNT(*) FROM resources").fetchone()[0])

# 题里的图标记命名，能否反推页
r = c.execute("SELECT id,resource_id,stem,images FROM questions WHERE resource_id=31753 LIMIT 1").fetchone()
print('\n#%d images=%s' % (r['id'], str(r['images'])[:120]))
print('stem 图片标记：', re.findall(r'【IMG:([^】]+)】', r['stem'] or '')[:6])

# media 目录
d = r'E:\jin\netclass\data\media'
if os.path.isdir(d):
    subs = os.listdir(d)
    print('\nmedia 子目录 %d 个，样例：' % len(subs), subs[:6])
    one = os.path.join(d, subs[0])
    print('  其中一个:', subs[0], os.listdir(one)[:6])
c.close()
