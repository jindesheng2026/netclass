# -*- coding: utf-8 -*-
import json
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
c.execute("PRAGMA busy_timeout=900000")

UNIT = u'(°|℃|度|米|厘米|分米|毫米|cm|m|dm|mm|千米|kg|g|N|J|W|V|A|Ω|Pa|元|个|人|只|次|种|条|张|块|秒|分|小时|分钟|天|年|月|吨|升|毫升|立方米|平方米|平方厘米|万元|亿元|％|%)?'
SYM = (u'√', u'×', u'对', u'错', u'正确', u'错误')
PAR = re.compile(u'（[^（）]*）')


def tail_ok(t):
    t = re.sub(u'(\\n\\s*【IMG:[^】]*】)+\\s*$', '', t)
    t = re.sub(u'\\s*（[^）]{0,60}）\\s*$', '', t)
    t = re.sub(u'\\n\\s*\\d{1,3}\\s*[．.]\\s*$', '', t)
    return re.fullmatch(u'\\s*' + UNIT + u'\\s*[．.。；]?\\s*', t) is not None

apply = '--apply' in sys.argv
BAC = []
stat = {'C': 0, 'Bsym': 0, 'B': 0}


def in_paren(s, pos):
    return any(m.start() < pos < m.end() for m in PAR.finditer(s))


for q, qt, a, s in c.execute("select id,qtype,answer,stem from questions "
                             "where qtype in ('fill','solve') and answer is not null and answer<>''"):
    s0 = s or ''
    if not s0:
        continue
    vs = []
    for v in re.split(u'[；;]', (a or '').strip()):
        v = v.strip().rstrip(u'．。.').strip()
        if v and len(v) <= 18 and u'【' not in v and u'\\n' not in v:
            vs.append(v)
    if not vs:
        continue
    s1 = s0.rstrip()
    hitC = False
    for v in vs:
        m = re.search(u'(\\n|^)\\s*\\d{1,3}\\s*[．.]\\s*' + re.escape(v) + u'\\s*$', s1)
        if m and int(re.search(u'\\d{1,3}', m.group(0)).group(0)) <= 120:
            s1 = s1[:m.start()].rstrip()
            hitC = True
            break
    s2 = s1
    hitB = None
    for v in vs:
        if v in SYM:
            for m in re.finditer(u'\\s' + re.escape(v) + u'\\s*([．.。])?(\\s*（判断对错）)?\\s*$', s2):
                cand = s2[:m.start()] + (m.group(2) or '') + s2[m.end():]
                cand = cand.replace(u'．．', u'．').replace(u'。。', u'。').strip()
                if cand.endswith((u'．', u'。', u'）')):
                    s2 = cand
                    hitB = 'sym'
                    break
            if hitB:
                break
            continue
        hit = False
        for m in re.finditer(u'\\s' + re.escape(v) + u'(\\s*[．.。，]|\\s)', s2):
            if in_paren(s2, m.start()):
                continue
            after = s2[m.end() - 1:] if s2[m.end() - 1] in u'．.。，' else s2[m.end():]
            if not tail_ok(after):
                continue
            s2 = s2[:m.start()] + u'　' + s2[m.end():]
            hit = True
            hitB = 'val'
            break
        if hit:
            break
    if (hitC or hitB) and s2 != s0:
        BAC.append((q, s0, s2))
        if hitC:
            stat['C'] += 1
        if hitB == 'sym':
            stat['Bsym'] += 1
        elif hitB == 'val':
            stat['B'] += 1


def diffwin(o, n, w=26):
    i = 0
    while i < min(len(o), len(n)) and o[i] == n[i]:
        i += 1
    return repr(o[max(0, i - w):i + w].replace('\n', ' / ')) + '  =>  ' + repr(n[max(0, i - w):i + w + 12].replace('\n', ' / '))


print('命中：C', stat['C'], 'B判断题', stat['Bsym'], 'B值挖空', stat['B'], '合计', len(BAC))
for q, o, n in BAC[:16]:
    print(' ', q, '|', diffwin(o, n))
json.dump([(q, o, n) for q, o, n in BAC], open(r"E:\jin\netclass\data\_l09_bac.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
if apply:
    c.execute("create table if not exists _d445_bak (id INTEGER, field TEXT, old TEXT, new TEXT)")
    c.executemany("insert into _d445_bak values (?,?,?,?)", [(q, 'stem', o, n) for q, o, n in BAC])
    c.executemany("update questions set stem=? where id=?", [(n, q) for q, o, n in BAC])
    c.commit()
    print('已写库', len(BAC))

