# -*- coding: utf-8 -*-
"""fig_orphan 第九轮：回补“文本里有【IMG:（未闭合）」却被清空数组”的题
fix4/fix5 的零引用判定要求标记闭合，未闭合标记（【IMG:xxx 缺 】）被当作无引用 → 数组被清，图裂。
处理：恢复旧 images + 用 fix3 规则补/删未闭合标记。
"""
import sys, json, re, os, sqlite3, datetime

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
OPEN_TAG = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})')


def fix_text(t):
    if not t:
        return t, 0
    out, pos, n = [], 0, 0
    for m in OPEN_TAG.finditer(t):
        end = m.end()
        if end < len(t) and t[end] == '】':
            continue
        name = m.group(1).strip()
        if '【IMG:%s】' % name in t or '【FIG:%s】' % name in t:
            out.append(t[pos:m.start()]); pos = end; n += 1
        else:
            out.append(t[pos:end]); out.append('】'); pos = end; n += 1
    if not n:
        return t, 0
    out.append(t[pos:])
    return ''.join(out), n


conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row

ids = [r[0] for r in conn.execute(
    "SELECT qid FROM q_review_log WHERE code='FIGFIX' AND action IN ('fig_drop_orphan','fig_mark2')")]

bak = {}
for r in conn.execute("SELECT qid, rid, act FROM _figmark_bak ORDER BY at DESC"):
    if r['qid'] in bak:
        continue
    if isinstance(r['rid'], int) or (isinstance(r['rid'], str) and r['rid'].isdigit()):
        continue
    bak[r['qid']] = r['act']

plan = []
for qid in ids:
    row = conn.execute("SELECT stem, options, answer, analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not row:
        continue
    text = '\n'.join([row['stem'] or '', row['options'] or '', row['answer'] or '', row['analysis'] or ''])
    if '【IMG' not in text and '【FIG' not in text:
        continue
    orig = bak.get(qid)
    if not orig:
        continue
    try:
        arr = json.loads(orig)
    except Exception:
        continue
    if not arr:
        continue
    ns, n1 = fix_text(row['stem'])
    no, n2 = fix_text(row['options'])
    na, n3 = fix_text(row['answer'])
    nx, n4 = fix_text(row['analysis'])
    plan.append((qid, arr, ns, no, na, nx, n1 + n2 + n3 + n4))

print('回补 %d 题（恢复数组 + 修未闭合标记 %d 处）' % (len(plan), sum(p[6] for p in plan)))
for p in plan[:3]:
    print('  #%s %s' % (p[0], p[1]))

if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
for qid, arr, ns, no, na, nx, n in plan:
    conn.execute("UPDATE questions SET stem=?, options=?, answer=?, analysis=?, images=? WHERE id=?",
                 (ns, no, na, nx, json.dumps(arr, ensure_ascii=False), qid))
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | restored_unclosed' "
                 "WHERE qid=? AND flag='fig_orphan'", (qid,))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (qid, 'FIGFIX', 'fig_restore_unclosed', 'n=%d fix=%d' % (len(arr), n), now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已回补 %d 题；剩余 fig_orphan 在池 %d' % (len(plan), left))
conn.close()