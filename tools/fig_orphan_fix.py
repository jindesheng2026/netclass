# -*- coding: utf-8 -*-
r"""fig_orphan 处置：题干没引用但 images 数组里有图。

分三类走（默认 dry run，--apply 才写库）：
  A 可补标记：单图 + 题干有「如图/下图/图中/见图」+ 图不是空白 → 在指引词后插 【IMG:文件名】
  B 空白图：非白像素 <0.6% 的裁图（多是裁偏的白板）→ 清空该题 images 数组（不改题干）
  C 其它：无指引但图有内容 / 多图 → 不动，只统计，留给人工

写库前备份到 _figmark_bak(qid,rid,old_stem,old_images,act,at)，并在 q_review_log 记 FIGFIX。
"""
import sys, re, json, os, sqlite3, time
from PIL import Image, ImageChops

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
MED = r'E:\jin\netclass\data\media'
IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
GUIDE = re.compile(r'(如\s*图\s*\d*|下\s*图|上\s*图|见\s*图|图\s*中)')
WHITE_RATIO = 0.006          # 非白像素占比低于此值判为空白图

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row


def is_blank(path):
    """非白像素占比 < WHITE_RATIO 判空白；读不了就当空白（避免把坏图塞进题干）"""
    try:
        im = Image.open(path)
        im = im.convert('L')
        if im.size[0] * im.size[1] > 400000:          # 大图先缩，省时间
            im = im.resize((im.size[0] // 2 or 1, im.size[1] // 2 or 1))
        px = list(im.getdata())
        dark = sum(1 for v in px if v < 235)
        return dark < len(px) * WHITE_RATIO
    except Exception:
        return True


rows = conn.execute("""SELECT q.id, q.resource_id, q.seq, q.qtype, q.stem, q.options, q.images
                       FROM quality_flags f JOIN questions q ON q.id=f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

planA, planB, planC = [], [], []
for r in rows:
    try:
        arr = json.loads(r['images'] or '[]')
    except Exception:
        arr = []
    if not arr:
        continue
    paths = [os.path.join(MED, str(r['resource_id']), os.path.basename(x)) for x in arr]
    exists = [p for p in paths if os.path.exists(p)]
    if not exists:
        planC.append((r, 'fig_lost'))
        continue
    blanks = [is_blank(p) for p in paths]
    stem = r['stem'] or ''
    guide = GUIDE.search(stem)
    if len(arr) == 1 and guide and not blanks[0]:
        planA.append(r)
    elif all(blanks):
        planB.append(r)
    else:
        planC.append((r, 'multi' if len(arr) > 1 else 'no_guide'))

print(u'待处置 %d 题：A 可补标记 %d，B 空白图清数组 %d，C 不动 %d'
      % (len(rows), len(planA), len(planB), len(planC)))
import collections
print(u'C 细分', dict(collections.Counter(x[1] for x in planC)))

if not APPLY:
    for r in planA[:5]:
        arr = json.loads(r['images'])
        m = GUIDE.search(r['stem'])
        pos = m.end()
        new = r['stem'][:pos] + u'【IMG:%s】' % os.path.basename(arr[0]) + r['stem'][pos:]
        print(u'  A #%s | %s' % (r['id'], new[:90].replace('\n', ' ')))
    for r in planB[:3]:
        print(u'  B #%s %s | %s' % (r['id'], r['images'], (r['stem'] or '')[:60].replace('\n', ' ')))
    print(u'（dry run，加 --apply 执行）')
    sys.exit(0)

conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak(
    qid INTEGER PRIMARY KEY, rid INTEGER, act TEXT, old_stem TEXT, old_images TEXT, at TEXT)""")
now = time.strftime('%Y-%m-%d %H:%M:%S')
nb = 0
for r in planA:
    arr = json.loads(r['images'])
    m = GUIDE.search(r['stem'])
    if not m:
        continue
    pos = m.end()
    mark = u'【IMG:%s】' % os.path.basename(arr[0])
    if mark in r['stem']:
        continue
    newstem = r['stem'][:pos] + mark + r['stem'][pos:]
    conn.execute('INSERT OR REPLACE INTO _figmark_bak VALUES(?,?,?,?,?,?)',
                 (r['id'], r['resource_id'], 'mark', r['stem'], r['images'], now))
    conn.execute('UPDATE questions SET stem=? WHERE id=?', (newstem, r['id']))
    conn.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='fig_orphan'", (r['id'],))
    conn.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                    VALUES(?,?,?,?,?,?,?)""",
                 (r['id'], r['resource_id'], 'FIGFIX', 'fig_mark', mark, 2, now))
    nb += 1
    if nb % 100 == 0:
        conn.commit()

na = 0
for r in planB:
    conn.execute('INSERT OR REPLACE INTO _figmark_bak VALUES(?,?,?,?,?,?)',
                 (r['id'], r['resource_id'], 'clear_img', r['stem'], r['images'], now))
    conn.execute("UPDATE questions SET images='[]' WHERE id=?", (r['id'],))
    conn.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='fig_orphan'", (r['id'],))
    conn.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                    VALUES(?,?,?,?,?,?,?)""",
                 (r['id'], r['resource_id'], 'FIGFIX', 'fig_clear_blank', '空白裁图', 2, now))
    na += 1
    if na % 200 == 0:
        conn.commit()
conn.commit()
print(u'已补标记 %d 题、清空白数组 %d 题；剩余 fig_orphan 在池 %d'
      % (nb, na, conn.execute("""SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid
                                 WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchone()[0]))