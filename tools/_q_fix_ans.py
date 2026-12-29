# -*- coding: utf-8 -*-
"""R2 答案混解析：只修「答案里带故答案为/答：」的 fill/choice/judge，截到短值
dry run 默认；--run 才写库，写前备份到 _ansfix_bak_20261210"""
import sqlite3, re, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

PAT = re.compile(u'故答案为\\s*[：:]?\\s*([^。；\\n]{1,40})|答\\s*[：:]\\s*([^。\\n]{1,40})')
rows = c.execute(
    "SELECT id, resource_id, qtype, answer FROM questions WHERE qtype IN ('fill','choice','judge') "
    "AND has_answer=1 AND LENGTH(answer)>18 AND (answer LIKE '%故答案为%' OR answer LIKE '%答：%')").fetchall()
print('候选 %d 题' % len(rows))


def fix(ans):
    ms = list(PAT.finditer(ans))
    if not ms:
        return None
    vals = []
    for m in ms:
        v = (m.group(1) or m.group(2) or '').strip(' ：:，,')
        if v and v not in vals:
            vals.append(v)
    if not vals:
        return None
    v = vals[0].strip()
    # 只要短、干净的值：长度 ≤ 24、不含解题词
    if len(v) > 24 or re.search(u'解：|根据|所以|因为|本题', v):
        return None
    return v


plan = []
for r in rows:
    v = fix(r['answer'])
    if v and v != r['answer']:
        plan.append((r['id'], r['resource_id'], r['qtype'], r['answer'], v))
print('可修 %d 题' % len(plan))
for p in plan[:6]:
    print('  #%d %s | [%s] → [%s]' % (p[0], p[2], p[3][:50].replace('\n', ' '), p[4]))

if not RUN:
    print('\n（dry run，未写库；加 --run 执行）')
    sys.exit(0)

c.execute("CREATE TABLE IF NOT EXISTS _ansfix_bak_20261210 (id INTEGER PRIMARY KEY, answer TEXT, fixed TEXT)")
for qid, rid, qt, old, new in plan:
    c.execute("INSERT OR REPLACE INTO _ansfix_bak_20261210(id,answer,fixed) VALUES(?,?,?)", (qid, old, new))
    c.execute("UPDATE questions SET answer=? WHERE id=?", (new, qid))
c.commit()
print('已修 %d 题，备份表 _ansfix_bak_20261210' % len(plan))
