# -*- coding: utf-8 -*-
"""D438b：下标数字被拍平（a2020 / S2019）回原卷核验后还原为 Unicode 下标

渲染侧 D260 已把 U+2080-2089 转 <sub>，所以存 Unicode 下标是对的口径。
用法：python _e94_sub.py [--apply]
"""
import os
import re
import sys
import json
import time
import collections
import sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")

SUP = dict(zip(u'0123456789', u'⁰¹²³⁴⁵⁶⁷⁸⁹'))
SUB = dict(zip(u'0123456789', u'₀₁₂₃₄₅₆₇₈₉'))
IMG_TAG = re.compile(u'【(?:IMG|FIG):[^】]*】')
TOK = re.compile(u'([A-Za-z])((?:19|20)[0-9]{2})')
BAD_AFTER = u'年月日届版号次元'
REV = {c: str(i) for i, c in enumerate(u'⁰¹²³⁴⁵⁶⁷⁸⁹')}
REV.update({c: str(i) for i, c in enumerate(u'₀₁₂₃₄₅₆₇₈₉')})
CACHE = r"E:\jin\netclass\data\export\_d438_src"
APPLY = '--apply' in sys.argv

def de_script(s):
    return ''.join(REV.get(ch, ch) for ch in (s or ''))

def norm_ws(s):
    return re.sub(u'[ \t\u3000\r\n]+', u' ', (s or '')).strip()

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

hits = json.load(open(r"E:\jin\netclass\data\export\_d438_hits.json", encoding='utf-8'))

def src_of(rid):
    fp = os.path.join(CACHE, '%s.txt' % rid)
    if os.path.exists(fp):
        return open(fp, encoding='utf-8').read()
    return None

def classify(src, tok, pre):
    tail = de_script(pre)[-5:]
    kinds = collections.defaultdict(int)
    for kind, t in (('sup', tok[:1] + ''.join(SUP[c] for c in tok[1:])),
                    ('sub', tok[:1] + ''.join(SUB[c] for c in tok[1:])),
                    ('plain', tok)):
        for m in re.finditer(re.escape(t), src):
            back = de_script(src[max(0, m.start() - 13):m.start()])
            if back.endswith(tail):
                kinds[kind] += 1
    return kinds

out = []
for h in hits:
    q = cur.execute('select stem from questions where id=?', (h['id'],)).fetchone()
    if not q:
        continue
    stem = q['stem'] or ''
    imgs = [(m.start(), m.end()) for m in IMG_TAG.finditer(stem)]
    src = src_of(h['rid'])
    reps = []
    for m in TOK.finditer(stem):
        if any(a <= m.start() < b for a, b in imgs):
            continue
        nxt = stem[m.end():m.end() + 1]
        if nxt in BAD_AFTER:
            continue
        if not src:
            continue
        pre = norm_ws(IMG_TAG.sub(' ', stem[max(0, m.start() - 9):m.start()]))
        kinds = classify(src, m.group(0), pre)
        if not kinds:
            continue
        best = max(kinds.items(), key=lambda kv: kv[1])[0]
        if best == 'sub':
            tok = m.group(0)
            reps.append((m.start(), m.end(), tok[:1] + ''.join(SUB[c] for c in tok[1:])))
    if reps:
        s = stem
        for a, b, t in sorted(reps, reverse=True):
            s = s[:a] + t + s[b:]
        out.append({'id': h['id'], 'rid': h['rid'], 'n': len(reps), 'old': stem, 'new': s})
    else:
        out.append({'id': h['id'], 'rid': h['rid'], 'n': 0})

json.dump(out, open(r"E:\jin\netclass\data\export\_d438_sub_plan.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
subq = [r for r in out if r['n']]
print('可还原下标题 %d，位置 %d' % (len(subq), sum(r['n'] for r in subq)))
for r in subq[:12]:
    print('--- #%s(%d处)\n 旧: %s\n 新: %s' % (r['id'], r['n'], r['old'][:100], r['new'][:100]))

if APPLY and subq:
    cur.execute('drop table if exists _d438_sub_bak')
    cur.execute('create table _d438_sub_bak(id integer primary key, stem_old text, stem_new text)')
    for r in subq:
        cur.execute('insert into _d438_sub_bak values(?,?,?)', (r['id'], r['old'], r['new']))
        cur.execute('update questions set stem=? where id=?', (r['new'], r['id']))
    con.commit()
    print('已写库', cur.execute('select count(*) from _d438_sub_bak').fetchone()[0])
