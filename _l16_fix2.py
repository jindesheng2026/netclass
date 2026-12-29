# -*- coding: utf-8 -*-
import json
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
c.execute("PRAGMA busy_timeout=900000")

UNIT = u'(°|℃|度|米|厘米|分米|毫米|cm|m|dm|mm|千米|kg|g|N|J|W|V|A|Ω|Pa|元|个|人|只|次|种|条|张|块|秒|分|小时|分钟|天|年|月|吨|升|毫升|立方米|平方米|平方厘米|万元|亿元|％|%)?'
PAR = re.compile(u'（[^（）]*）')
OPT = re.compile(u'(^|\\s)[ABCD][．.]')
apply = '--apply' in sys.argv
BAC = []


def in_paren(s, pos):
    return any(m.start() < pos < m.end() for m in PAR.finditer(s))


def tail_ok(t, v):
    t = re.sub(u'(\\n\\s*【IMG:[^】]*】)+\\s*$', '', t)
    t = re.sub(u'\\s*（[^）]{0,60}）\\s*$', '', t)
    t = re.sub(u'\\n\\s*\\d{1,3}\\s*[．.]\\s*$', '', t)
    if not t.strip():
        return False
    m = re.fullmatch(u'\\s*' + UNIT + u'\\s*[．.。；]\\s*', t)
    if not m:
        return False
    if len(v.strip()) == 1 and not (m.group(1) or '').strip():
        return False
    return True


for q, a, s in c.execute("select id,answer,stem from questions "
                         "where qtype in ('fill','solve') and answer is not null and answer<>''"):
    s0 = s or ''
    if not s0 or u'解：' in s0[:12] or s0.count(u'＝') >= 3:
        continue
    vs = []
    for v in re.split(u'[；;]', (a or '').strip()):
        v = v.strip().rstrip(u'．。.').strip()
        if v and 1 <= len(v) <= 16 and u'【' not in v and u'\\n' not in v and not re.match(u'^[ABCD]$', v):
            vs.append(v)
    if not vs:
        continue
    for v in vs:
        for m in re.finditer(u'\\s' + re.escape(v) + u'(\\s*[．.。，]|\\s)', s0):
            if in_paren(s0, m.start()):
                continue
            if OPT.search(s0):
                continue
            after = s0[m.end() - 1:] if s0[m.end() - 1] in u'．.。，' else s0[m.end():]
            if not tail_ok(after, v):
                continue
            line_start = s0.rfind(u'\n', 0, m.start()) + 1
            if re.match(u'[一二三四五六七八九十]+、', s0[line_start:line_start + 3]):
                continue
            if re.search(u'选一选|填一填|算一算|想一想|判一判|连一连', s0[line_start:line_start + 40]):
                continue
            tail_ch = m.group(0)[-1] if m.group(0)[-1] in u'．.。，' else u''
            new = (s0[:m.start()] + u'　' + tail_ch + s0[m.end():]).rstrip()
            if new != s0:
                BAC.append((q, s0, new))
            break
        else:
            continue
        break

print('第二批待改', len(BAC))
for q, o, n in BAC[:20]:
    print('-' * 60)
    print(q)
    print(' OLD ...', o[-70:].replace('\n', ' ⏎ '))
    print(' NEW ...', n[-70:].replace('\n', ' ⏎ '))
json.dump(BAC, open(r"E:\jin\netclass\data\_l16_bac.json", 'w', encoding='utf-8'), ensure_ascii=False)
if apply:
    c.execute("create table if not exists _d445_b2_bak (id INTEGER, field TEXT, old TEXT, new TEXT)")
    c.executemany("insert into _d445_b2_bak values (?,?,?,?)", [(q, 'stem', o, n) for q, o, n in BAC])
    c.executemany("update questions set stem=? where id=?", [(n, q) for q, o, n in BAC])
    c.commit()
    print('已写库', len(BAC))
