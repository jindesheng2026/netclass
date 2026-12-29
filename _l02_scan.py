# -*- coding: utf-8 -*-
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"

ANS_RE = re.compile(
    u'故答案为[：:]\\s*([^，。；\\n]{1,30})'
    u'|故填[：:]?\\s*([^，。；\\n]{1,30})'
    u'|答案为[：:]\\s*([^，。；\\n]{1,30})'
    u'|应填[：:]?\\s*([^，。；\\n]{1,30})'
)


def ans_of(analysis):
    if not analysis:
        return None
    for m in ANS_RE.finditer(analysis):
        v = [g for g in m.groups() if g]
        if not v:
            continue
        t = v[0].strip().rstrip('．.').strip()
        t = t.replace('【IMG', '').strip()
        if t and len(t) <= 24:
            return t
    return None


c = sqlite3.connect(DB)
rows = c.execute("select id,qtype,stem,analysis from questions "
                 "where qtype in ('fill','solve') and has_answer=1").fetchall()
print('填空/解答库内', len(rows))
hit = []
noregex = 0
for qid, qt, stem, anal in rows:
    a = ans_of(anal)
    if not a:
        noregex += 1
        continue
    s = stem or ''
    # 答案值在题干里被两侧空格（或 =/是/为 后空格）包夹
    core = a.replace('°', '').strip()
    if not core:
        continue
    pat = u'(=|是|为|等于|等于)\\s*' + re.escape(core) + u'\\s*'
    for m in re.finditer(pat, s):
        # 排除题干末尾（后面直接就是句号/空）
        tail = s[m.end():m.end() + 6]
        if re.match(u'[°．.。、，；）)】]|$', tail) and m.start() < len(s) - len(core) - 2:
            hit.append((qid, qt, a, s[max(0, m.start() - 20):m.end() + 10], s[-(len(core) + 5):]))
            break
print('答案夹在题干中间的候选', len(hit))
for h in hit[:30]:
    print(h[0], h[1], '| ans=', h[2], '| ctx=', repr(h[3]))
