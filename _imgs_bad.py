# -*- coding: utf-8 -*-
import sys, json, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

bad = []
mx = []
cur = conn.execute("select id,resource_id,images from questions where images not in ('[]','','null')")
while True:
    rows = cur.fetchmany(20000)
    if not rows: break
    for qid, rid, imgs in rows:
        try:
            arr = json.loads(imgs)
            if not isinstance(arr, list):
                bad.append((qid, rid, imgs))
                continue
            n = len(arr)
            if n >= 30:
                mx.append((n, qid, rid))
        except Exception:
            bad.append((qid, rid, imgs))
print('坏JSON', len(bad))
for qid, rid, imgs in bad[:8]:
    print('  #%d 卷%d: %s' % (qid, rid, (imgs or '')[:110]))
mx.sort(reverse=True)
print('清理后元素数>=30的题', len(mx), '前8:')
for n, qid, rid in mx[:8]:
    print('  %d 张  #%d 卷%d' % (n, qid, rid))
