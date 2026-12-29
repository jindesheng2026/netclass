# -*- coding: utf-8 -*-
import json
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
c.execute("PRAGMA busy_timeout=900000")
hit = json.load(open(r"E:\jin\netclass\data\_l06_hit.json", encoding='utf-8'))

UNIT = u'(°|℃|度|米|厘米|分米|毫米|cm|m|dm|mm|千米|kg|g|N|J|W|V|A|Ω|Pa|元|个|人|只|次|种|条|张|块|秒|分|小时|分钟|天|年|月|吨|升|毫升|立方米|平方米|平方厘米|万元|亿元|％|%)?'
TAIL_OK = re.compile(u'^\\s*' + UNIT + u'\\s*[．.。]?\\s*（[^）]{0,50}）?\\s*'
                      u'(\\s*\\n\\s*【IMG:[^】]*】\\s*)*' u'(\\s*\\n\\s*\\d{1,3}\\s*[．.]\\s*)?$')
SYM = (u'√', u'×', u'对', u'错', u'T', u'F', u'正确', u'错误')
PAR = re.compile(u'（[^（）]*）')

apply = '--apply' in sys.argv
BAC = []


def stem_of(q):
    r = c.execute("select stem from questions where id=?", (q,)).fetchone()
    return r[0] if r else None


def in_paren(s, pos):
    return any(m.start() < pos < m.end() for m in PAR.finditer(s))


# C：删题干尾部「题号．答案」
for q, v in hit['C']:
    s = stem_of(q)
    if not s:
        continue
    new = re.sub(u'(\\n|^)\\s*\\d{1,3}\\s*[．.]\\s*' + re.escape(v) + u'\\s*$', u'', s).rstrip()
    if new and new != s.strip():
        BAC.append((q, 'stem', s, new))
        print('[C]', q, repr(s[-34:]), '->', repr(new[-28:]))

# B：挖掉填进末位空位的答案
for q, v, _ in hit['B']:
    s = stem_of(q)
    if not s:
        continue
    if v in SYM:
        new = None
        for m in re.finditer(u'\\s' + re.escape(v) + u'\\s*([．.。])(\\s*（判断对错）)?\\s*$', s.rstrip()):
            new = s[:m.start()] + (m.group(2) or '') + s[m.end():]
        if new:
            new = new.replace(u'．．', u'．').replace(u'。。', u'。').strip()
            if new != s and new.endswith((u'．', u'。', u'）')):
                BAC.append((q, 'stem', s, new))
                print('[B-sym]', q, repr(s[-34:]), '->', repr(new[-28:]))
        continue
    new = s
    for m in list(re.finditer(u'\\s' + re.escape(v) + u'(\\s*[．.。，]|\\s)', new)):
        if in_paren(new, m.start()):
            continue
        after = new[m.end() - 1:] if new[m.end() - 1] in u'．.。，' else new[m.end():]
        if not TAIL_OK.match(after):
            continue
        lead = u' ' if new[m.start() - 1:m.start()] == u' ' else u''
        new = new[:m.start()] + u'　' + new[m.end():]
        break
    if new != s:
        BAC.append((q, 'stem', s, new))
        print('[B]', q, 'v=', v, repr(s[-40:].replace('\n', ' / ')), '->', repr(new[-34:].replace('\n', ' / ')))

print('\n合计待改', len(BAC), '其中有变化', sum(1 for a in BAC if a[2] != a[3]))
json.dump(BAC, open(r"E:\jin\netclass\data\_l08_bac.json", 'w', encoding='utf-8'), ensure_ascii=False)
if apply:
    c.execute("create table if not exists _d445_bak (id INTEGER, field TEXT, old TEXT, new TEXT)")
    c.executemany("insert into _d445_bak values (?,?,?,?)", BAC)
    c.executemany("update questions set stem=? where id=?", [(n, q) for q, f, o, n in BAC])
    c.commit()
    print('已写库', len(BAC))
