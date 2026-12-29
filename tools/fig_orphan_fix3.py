# -*- coding: utf-8 -*-
"""fig_orphan 第三轮：题干里【IMG:xxx 少了右括号，导致「无引用」误判。

规则（只动 fig_orphan 现存题）：
  · 同一个图名已经有一份闭合的【IMG:name】 → 删掉这段残破的裸标记
  · 没有闭合版本 → 直接补右括号
默认 dry run，--apply 写库；备份 _figmark_bak，日志 FIGFIX/fig_close_tag。
"""
import sys, re, json, os, sqlite3, time

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
OPEN_TAG = re.compile(r'【\s*IMG\s*[:：]\s*([^】\n【]{1,150})')

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.options
                       FROM quality_flags f JOIN questions q ON q.id=f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()


def fix_text(t):
    """返回 (新文本, 改动说明列表)"""
    if not t:
        return t, []
    out, pos, acts = [], 0, []
    for m in OPEN_TAG.finditer(t):
        end = m.end()
        if end < len(t) and t[end] == u'】':      # 已闭合
            continue
        name = m.group(1).strip()
        closed = u'【IMG:%s】' % name
        if closed in t:                            # 同一张图已有闭合标记 → 删残片
            out.append(t[pos:m.start()])
            pos = end
            acts.append('drop:%s' % name)
        else:                                      # 补右括号
            out.append(t[pos:end])
            out.append(u'】')
            pos = end
            acts.append('close:%s' % name)
    if not acts:
        return t, []
    out.append(t[pos:])
    return ''.join(out), acts


plan = []
for r in rows:
    ns, a1 = fix_text(r['stem'])
    no, a2 = fix_text(r['options'])
    if a1 or a2:
        plan.append((r, ns, no, a1 + a2))

print(u'命中 %d 题（残破标记）' % len(plan))
if not APPLY:
    for r, ns, no, acts in plan[:5]:
        print(u'  #%s %s' % (r['id'], acts))
        print(u'     …%s' % ns[-80:].replace('\n', ' '))
    print(u'（dry run，加 --apply 执行）')
    sys.exit(0)

conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak(
    qid INTEGER PRIMARY KEY, rid INTEGER, act TEXT, old_stem TEXT, old_images TEXT, at TEXT)""")
now = time.strftime('%Y-%m-%d %H:%M:%S')
n = 0
for r, ns, no, acts in plan:
    conn.execute('INSERT OR REPLACE INTO _figmark_bak VALUES(?,?,?,?,?,?)',
                 (r['id'], r['resource_id'], 'close_tag', r['stem'], None, now))
    conn.execute('UPDATE questions SET stem=?, options=? WHERE id=?', (ns, no, r['id']))
    conn.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='fig_orphan'", (r['id'],))
    conn.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
                 (r['id'], r['resource_id'], 'FIGFIX', 'fig_close_tag', ','.join(acts[:3])[:60], 2, now))
    n += 1
    if n % 100 == 0:
        conn.commit()
conn.commit()
print(u'已修 %d 题；剩余 fig_orphan 在池 %d' % (n, conn.execute(
    """SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid
       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchone()[0]))
