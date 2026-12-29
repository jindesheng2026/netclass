# -*- coding: utf-8 -*-
u"""^ 表示规范统一：单字符幂 -> Unicode 上标；数字^数字 -> ～；中文^ -> 去 ^
用法: python _caret_fix.py            (dry)
      python _caret_fix.py --apply
"""
import sqlite3, sys, re, json, time
sys.stdout.reconfigure(encoding='utf-8')

APPLY = '--apply' in sys.argv
SUP = str.maketrans('0123456789', u'⁰¹²³⁴⁵⁶⁷⁸⁹')
PRECH = u'A-Za-z\\)\\]\u4e00-\u9fff' + u'𝑥𝑦𝑧𝑚𝑛𝑎𝑏𝑐𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤' + u'²³⁰¹⁴⁵⁶⁷⁸⁹'
R_RANGE = re.compile(u'(?<![0-9])([0-9]{2,4})\\^([0-9]{2,4})(?![0-9])')
R_NOISE = re.compile(u'([\\u4e00-\\u9fff])\\^(?=[\\u4e00-\\u9fff。，、；：\\s]|$)')
R_POW = re.compile(u'([%s])\\^([0-9])(?![0-9])' % PRECH)
R_MULTI = re.compile(u'([%s])\\^([A-Za-z0-9]{2,6})(?![A-Za-z0-9])' % PRECH)


def fix(s):
    if not s or u'^' not in s:
        return s, u''
    kinds = []
    s2 = R_RANGE.sub(u'\\1～\\2', s)
    if s2 != s:
        kinds.append(u'范围')
    s = s2
    s2 = R_NOISE.sub(u'\\1', s)
    if s2 != s:
        kinds.append(u'噪声')
    s = s2
    s2 = R_POW.sub(lambda m: m.group(1) + m.group(2).translate(SUP), s)
    if s2 != s:
        kinds.append(u'幂')
    s = s2
    return s, u','.join(kinds)


c = sqlite3.connect(r'data\app.db', timeout=900); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _caret_bak(qid INT PRIMARY KEY, rid INT, old_stem TEXT, new_stem TEXT, kinds TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
rows = c.execute("SELECT id,resource_id,stem FROM questions WHERE pickable=1 AND stem LIKE ?", (u'%^%',)).fetchall()
n = 0
stat = {}
sample = []
for r in rows:
    ns, kinds = fix(r['stem'])
    if not kinds or ns == r['stem']:
        continue
    n += 1
    for k in kinds.split(u','):
        stat[k] = stat.get(k, 0) + 1
    if len(sample) < 18:
        sample.append((r['id'], (r['stem'] or u'').replace(u'\n', u'|')[:90], ns.replace(u'\n', u'|')[:90], kinds))
    if APPLY:
        c.execute('INSERT OR REPLACE INTO _caret_bak VALUES(?,?,?,?,?,?)', (r['id'], r['resource_id'], r['stem'], ns, kinds, now))
        c.execute('UPDATE questions SET stem=? WHERE id=?', (ns, r['id']))
if APPLY:
    c.commit()
print(u'处理 %d 题  %s' % (n, u'已写库' if APPLY else u'dry'))
print(u'分类:', stat)
print(u'样本:')
for s in sample:
    print(u'  %s [%s]' % (s[0], s[3]))
    print(u'     旧 %s' % s[1])
    print(u'     新 %s' % s[2])
