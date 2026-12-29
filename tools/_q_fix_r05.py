# -*- coding: utf-8 -*-
"""R05 题干混入答题卡说明：删说明行；正文剩不足 20 字 → pickable=0（不入抽题池，保留数据）
dry run 默认，--run 写库，备份 _junk_bak_20261210"""
import sqlite3, re, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
JUNK = re.compile(u'请?在各?题(目)?的?答题区(域)?内?作答|超出黑色矩形|答案无效|密封线|装订线|此卷只装订|'
                  u'缺考标记|条形码粘贴处|答卷前|考生务必将|非选择题必须用|选择题必须用|填涂|准考证号|贴条形码')
NOISE2 = re.compile(u'^\\s*(?:第\\s*\\d+\\s*页|共\\s*\\d+\\s*页|得分|评卷人)')
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rows = c.execute(
    "SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%答题区域%' OR stem LIKE '%答案无效%' "
    "OR stem LIKE '%密封线%' OR stem LIKE '%装订线%' OR stem LIKE '%条形码粘贴%' "
    "OR stem LIKE '%此卷只装订%' OR stem LIKE '%答卷前%' OR stem LIKE '%考生务必%'").fetchall()
print('候选 %d 题' % len(rows))


def clean(st):
    keep = [x for x in (st or '').split('\n') if x.strip()
            and not JUNK.search(x) and not NOISE2.search(x)]
    return '\n'.join(keep).strip()


plan_del, plan_fix = [], []
for r in rows:
    n = clean(r['stem'])
    rest = re.sub(u'[\\s，。；：、（）()【】]', '', n)
    if len(rest) < 20:
        plan_del.append(r)
    else:
        if n != (r['stem'] or '').strip():
            plan_fix.append((r, n))
print('整题都是说明（→ pickable=0）%d 题；可删说明行保留正文 %d 题' % (len(plan_del), len(plan_fix)))
for r in plan_del[:3]:
    print('  DEL #%d %s' % (r['id'], (r['stem'] or '')[:60].replace('\n', ' ')))
for r, n in plan_fix[:3]:
    print('  FIX #%d 原%d字→%d字' % (r['id'], len(r['stem'] or ''), len(n)))

if not RUN:
    print('（dry run）'); sys.exit(0)
c.execute("CREATE TABLE IF NOT EXISTS _junk_bak_20261210 (id INTEGER PRIMARY KEY, stem TEXT, action TEXT)")
for r in plan_del:
    c.execute("INSERT OR REPLACE INTO _junk_bak_20261210(id,stem,action) VALUES(?,?,'pickable0')",
              (r['id'], r['stem']))
    c.execute("UPDATE questions SET pickable=0 WHERE id=?", (r['id'],))
for r, n in plan_fix:
    c.execute("INSERT OR REPLACE INTO _junk_bak_20261210(id,stem,action) VALUES(?,?,'clean')",
              (r['id'], r['stem']))
    c.execute("UPDATE questions SET stem=? WHERE id=?", (n, r['id']))
c.commit()
print('已处置：出池 %d 题 / 清说明 %d 题，备份 _junk_bak_20261210' % (len(plan_del), len(plan_fix)))
