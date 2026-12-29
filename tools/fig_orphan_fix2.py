# -*- coding: utf-8 -*-
"""fig_orphan 第二轮：题干/选项里已经把文件名当正文写进去了（裸 p12345_006.png），
把它换回【IMG:p12345_006.png】标记。只处理 fig_orphan 现存题里、且文件名确实在该题 images 数组中的。

默认 dry run，--apply 写库；备份进 _figmark_bak，日志 code=FIGFIX action=fig_bare2mark。
"""
import sys, re, json, os, sqlite3, time

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
BARE = re.compile(r'(?<!【IMG:)(?<!【IMG：)(?<!FIG:)(?<![0-9A-Za-z_])(p\d{3,}_\d+\.(?:png|jpg|jpeg|gif|wmf|emf|bmp|tiff))', re.I)

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.options, q.images
                       FROM quality_flags f JOIN questions q ON q.id=f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

plan = []
for r in rows:
    try:
        arr = json.loads(r['images'] or '[]')
    except Exception:
        arr = []
    have = set(os.path.basename(x).lower() for x in arr)
    if not have:
        continue
    fields = {}
    for k in ('stem', 'options'):
        t = r[k] or ''
        hits = [m.group(1) for m in BARE.finditer(t) if m.group(1).lower() in have]
        if hits:
            fields[k] = (t, hits)
    if fields:
        plan.append((r, fields))

print(u'命中 %d 题（可把裸文件名换回标记）' % len(plan))
if not APPLY:
    for r, fields in plan[:5]:
        for k, (t, hits) in fields.items():
            nt = BARE.sub(lambda m: u'【IMG:%s】' % m.group(1) if m.group(1).lower() in
                          set(os.path.basename(x).lower() for x in json.loads(r['images'] or '[]')) else m.group(0), t)
            print(u'  #%s %s: %s' % (r['id'], k, nt[:100].replace('\n', ' ')))
    print(u'（dry run，加 --apply 执行）')
    sys.exit(0)

conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak(
    qid INTEGER PRIMARY KEY, rid INTEGER, act TEXT, old_stem TEXT, old_images TEXT, at TEXT)""")
now = time.strftime('%Y-%m-%d %H:%M:%S')
n = 0
for r, fields in plan:
    have = set(os.path.basename(x).lower() for x in json.loads(r['images'] or '[]'))
    newstem = (r['stem'] or '')
    newopts = (r['options'] or '')
    detail = []
    for k, (t, hits) in fields.items():
        def rep(m):
            nm = m.group(1)
            if nm.lower() in have:
                detail.append(nm)
                return u'【IMG:%s】' % nm
            return m.group(0)
        nt = BARE.sub(rep, t)
        if k == 'stem':
            newstem = nt
        else:
            newopts = nt
    if newstem == (r['stem'] or '') and newopts == (r['options'] or ''):
        continue
    conn.execute('INSERT OR REPLACE INTO _figmark_bak VALUES(?,?,?,?,?,?)',
                 (r['id'], r['resource_id'], 'bare2mark', r['stem'], r['images'], now))
    conn.execute('UPDATE questions SET stem=?, options=? WHERE id=?', (newstem, newopts, r['id']))
    conn.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='fig_orphan'", (r['id'],))
    conn.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
                 (r['id'], r['resource_id'], 'FIGFIX', 'fig_bare2mark', ','.join(detail[:3])[:60], 2, now))
    n += 1
    if n % 50 == 0:
        conn.commit()
conn.commit()
print(u'已修 %d 题；剩余 fig_orphan 在池 %d' % (n, conn.execute(
    """SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid
       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchone()[0]))