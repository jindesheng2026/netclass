# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r'E:\jin\netclass')
import app, db
from PIL import Image

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        print('== 搜「长方形的周长为 26」 ==')
        rows = c.execute("select id,resource_id,seq,substr(stem,1,80) from questions where stem like '%长方形的周长为 26%' or stem like '%长方形的周长为26%'").fetchall()
        for r in rows:
            print(' ', tuple(r))
        print('== 搜 rid731663 seq 附近 ==')
        rows = c.execute("select id,seq,qtype,substr(stem,1,60),substr(answer,1,40) from questions where resource_id=731663 order by seq").fetchall()
        for r in rows:
            print('  seq%2d id=%d %s | %s | ans=%s' % (r[1], r[0], r[2], tuple(r)[3].replace('\n', ' '), tuple(r)[4].replace('\n', ' ')))

fp = r'E:\jin\netclass\data\media\741820\p741820_p2_2.png'
print('\n== 741820 p2_2 ==', os.path.isfile(fp))
if os.path.isfile(fp):
    print('  尺寸', Image.open(fp).size, '字节', os.path.getsize(fp))
