# -*- coding: utf-8 -*-
"""修 images 字段的坏 JSON（形如 -> [],rx_1.png,rx_1.png），重建为规范数组。"""
import sys, json, sqlite3, re, time, os
sys.path.insert(0, r'E:\jin\netclass')
APPLY = '--apply' in sys.argv
F = re.compile(r'[^,\[\]"\s]+\.[A-Za-z]{2,4}', re.I)
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
if APPLY:
    conn.execute("""CREATE TABLE IF NOT EXISTS _imgs_array_bak(
        qid INTEGER PRIMARY KEY, rid INTEGER, images TEXT, n_before INTEGER, n_after INTEGER, at TEXT)""")
    conn.commit()

n = 0
cur = conn.execute("select id,resource_id,images from questions where images not in ('[]','','null')")
while True:
    rows = cur.fetchmany(20000)
    if not rows: break
    for qid, rid, imgs in rows:
        try:
            arr = json.loads(imgs)
            if isinstance(arr, list):
                continue
        except Exception:
            pass
        toks = [os.path.basename(x) for x in F.findall(imgs or '')]
        toks = list(dict.fromkeys([t for t in toks if t.lower() not in ('null', 'none')]))
        n += 1
        if n <= 5:
            print(' 修复 #%d 卷%d: %s -> %s' % (qid, rid, (imgs or '')[:70], toks[:4]))
        if APPLY:
            ni = json.dumps(toks, ensure_ascii=False)
            conn.execute("INSERT OR REPLACE INTO _imgs_array_bak VALUES(?,?,?,?,?,?)",
                         (qid, rid, imgs, -1, len(toks), time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())))
            conn.execute("UPDATE questions SET images=? WHERE id=?", (ni, qid))
print(('APPLY' if APPLY else 'DRY '), '修复坏JSON题数', n)
if APPLY:
    conn.commit()
    print('备份总行', conn.execute('select count(*) from _imgs_array_bak').fetchone()[0])
