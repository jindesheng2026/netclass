# -*- coding: utf-8 -*-
import sys, re, json, sqlite3, os
sys.path.insert(0, r'E:\jin\netclass')

IMG = re.compile(u'【IMG:([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

rows = conn.execute("select id,resource_id,stem,options,answer,analysis,images from questions "
                    "where images is not null and images<>'[]' limit 6").fetchall()
for qid, rid, stem, opts, ans, ana, imgs in rows:
    print('--- #%d 卷%d' % (qid, rid))
    print('  images:', (imgs or '')[:220])
    txt = (stem or '') + '|' + (opts or '') + '|' + (ans or '') + '|' + (ana or '')
    print('  引用:', IMG.findall(txt))
    try:
        arr = json.loads(imgs)
        print('  解析后元素数', len(arr), '前3', arr[:3])
    except Exception as e:
        print('  JSON坏:', e)
