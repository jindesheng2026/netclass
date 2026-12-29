# -*- coding: utf-8 -*-
"""R04 收尾：解析尾部粘着的标签块（【知识点】/【考点】/【难度】…）整块截掉（dry 默认）

为什么算 R04：这些块在解析里往往出现两次（答案一份、解析一份），句级去重时被判重复；
   更麻烦的是它挤在解析末尾，讲评时最后一屏全是「【知识点】…」，看不出结论。

规则（只有这一条，其余不动）：
   第一处标签行之后的每一行都必须是标签行（没有正文），才整块截掉。
   标签夹在解析中间（后面还有讲题的正文）、或截完解析不足 10 字，一律不动。

用法：
  python tools\\_q_fix_r04.py          # dry run
  python tools\\_q_fix_r04.py --run    # 写库，备份 _r04_bak_日期
"""
import sqlite3, re, sys, time

DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')
MARK = re.compile(u'【知识点】|【考点】|【 标注】|【标注】|【难度】|【专题】')

c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
rows = c.execute(u"SELECT id,resource_id,analysis FROM questions WHERE "
                 u"analysis LIKE '%【知识点】%' OR analysis LIKE '%【考点】%' "
                 u"OR analysis LIKE '%【 标注】%' OR analysis LIKE '%【难度】%' "
                 u"OR analysis LIKE '%【专题】%'").fetchall()

hits = []
for r in rows:
    lines = (r['analysis'] or '').split('\n')
    idx = None
    for i, l in enumerate(lines):
        if MARK.search(l):
            idx = i
            break
    if idx is None:
        continue
    tail = [l for l in lines[idx:] if l.strip()]
    # 纯标点行（常见是个孤零零的「．」）不算正文，可以一起截掉
    def _junk(l):
        return bool(MARK.search(l)) or len(re.sub(u'[\\s．。；,、：:·\\-]', '', l)) == 0
    if not tail or not all(_junk(l) for l in tail):
        continue                       # 标签后面还有正文，不动
    head = '\n'.join(lines[:idx]).strip()
    if len(re.sub(u'\\s', '', head)) < 10:
        continue                       # 截完没什么了，不动
    hits.append((r, head))

print('可截尾：%d 题（候选 %d）' % (len(hits), len(rows)))
for r, head in hits[:10]:
    print('\n#%-8d 原 %d 字 → %d 字\n  尾部: %s\n  新尾: …%s'
          % (r['id'], len(r['analysis'] or ''), len(head),
             (r['analysis'] or '').replace('\n', ' ⏎ ')[-60:], head[-40:]))

if DRY:
    print('\ndry run，未写库。')
    c.close()
    sys.exit(0)

c.execute("""CREATE TABLE IF NOT EXISTS _r04_bak_%s(
    id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER, old_analysis TEXT, new_analysis TEXT, backup_at TEXT)""" % TAG)
now = time.strftime('%Y-%m-%d %H:%M:%S')
for r, head in hits:
    c.execute('INSERT INTO _r04_bak_%s(qid,rid,old_analysis,new_analysis,backup_at) VALUES(?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], r['analysis'], head, now))
    c.execute('UPDATE questions SET analysis=? WHERE id=?', (head, r['id']))
c.commit()
print('\n已写库 %d 题；备份 _r04_bak_%s' % (len(hits), TAG))
c.close()
