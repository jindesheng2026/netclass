# -*- coding: utf-8 -*-
"""D438 v2：逐处核，缓存源文本，只还原源头确为上标的位置

用法：python _e91_fix2.py [--apply]
"""
import os
import re
import sys
import json
import glob
import time
import collections
import sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit

SUP = dict(zip(u'0123456789', u'⁰¹²³⁴⁵⁶⁷⁸⁹'))
SUB = dict(zip(u'0123456789', u'₀₁₂₃₄₅₆₇₈₉'))
IMG_TAG = re.compile(u'【(?:IMG|FIG):[^】]*】')
TOK = re.compile(u'([A-Za-z）\\)])((?:19|20)[0-9]{2})')
BAD_AFTER = u'年月日届版号次元'
APPLY = '--apply' in sys.argv
CACHE = r"E:\jin\netclass\data\export\_d438_src"
os.makedirs(CACHE, exist_ok=True)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

hits = json.load(open(r"E:\jin\netclass\data\export\_d438_hits.json", encoding='utf-8'))
by_rid = collections.defaultdict(list)
for h in hits:
    by_rid[h['rid']].append(h)

def norm_ws(s):
    return re.sub(u'[ \t\u3000\r\n]+', u' ', (s or '')).strip()

REV = {c: str(i) for i, c in enumerate(u'⁰¹²³⁴⁵⁶⁷⁸⁹')}
REV.update({c: str(i) for i, c in enumerate(u'₀₁₂₃₄₅₆₇₈₉')})

def de_script(s):
    return ''.join(REV.get(ch, ch) for ch in (s or ''))

def src_of(rid):
    fp = os.path.join(CACHE, '%s.txt' % rid)
    if os.path.exists(fp):
        return open(fp, encoding='utf-8').read()
    row = cur.execute('select path from resources where id=?', (rid,)).fetchone()
    p = row['path'] if row else None
    if not p or not os.path.exists(p):
        return None
    try:
        out = textkit.extract_text_lines(p, prefix='r')
        lines = out[0] if isinstance(out, tuple) else out
    except Exception:
        return None
    s = norm_ws(' '.join(lines))
    open(fp, 'w', encoding='utf-8').write(s)
    return s

def classify(src, tok, pre):
    """tok 在源里的脚本形态；pre 为 DB 侧前置上下文"""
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

rows_out = []
d0 = time.time()
done = 0
for rid, hs in by_rid.items():
    src = src_of(rid)
    done += 1
    if done % 50 == 0:
        print('  卷 %d/%d  %.0fs' % (done, len(by_rid), time.time() - d0), flush=True)
    for h in hs:
        q = cur.execute('select stem from questions where id=?', (h['id'],)).fetchone()
        if not q:
            continue
        stem = q['stem'] or ''
        clean = norm_ws(IMG_TAG.sub(' ', stem))
        occ = []
        for m in TOK.finditer(clean):
            nxt = clean[m.end():m.end() + 1]
            if nxt in BAD_AFTER:
                continue
            pre = clean[max(0, m.start() - 9):m.start()]
            if not src:
                occ.append({'tok': m.group(0), 'kind': 'nosrc', 'pre': pre})
                continue
            kinds = classify(src, m.group(0), pre)
            best = max(kinds.items(), key=lambda kv: kv[1])[0] if kinds else 'notfound'
            occ.append({'tok': m.group(0), 'kind': best, 'pre': pre, 'cnt': dict(kinds)})
        sups = [o for o in occ if o['kind'] == 'sup']
        if sups:
            s = stem
            for o in sups:
                t = o['tok']
                i = s.find(t)
                if i >= 0:
                    s = s[:i] + t[:1] + ''.join(SUP[c] for c in t[1:]) + s[i + len(t):]
            rows_out.append({'id': h['id'], 'rid': rid, 'kind': 'sup', 'n': len(sups),
                             'old': stem, 'new': s, 'occ': occ})
        else:
            rows_out.append({'id': h['id'], 'rid': rid, 'kind': (occ[0]['kind'] if occ else 'none'),
                             'old': stem, 'occ': occ})

json.dump(rows_out, open(r"E:\jin\netclass\data\export\_d438_plan2.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
print('\n判型：', collections.Counter(r['kind'] for r in rows_out).most_common())
sup = [r for r in rows_out if r['kind'] == 'sup']
print('可还原题 %d，涉及位置 %d' % (len(sup), sum(r['n'] for r in sup)))
print('\n样例：')
for r in sup[:12]:
    print('  #%s(%d处) %s' % (r['id'], r['n'], r['new'][:80]))
nf = [r for r in rows_out if r['kind'] == 'notfound'][:8]
print('\nnotfound 抽样：')
for r in nf:
    print('  #%s  %s' % (r['id'], r['old'][:90]))
    print('     ', r['occ'])

if APPLY and sup:
    cur.execute('drop table if exists _d438_bak')
    cur.execute('create table _d438_bak(id integer primary key, stem_old text, stem_new text)')
    for r in sup:
        cur.execute('insert into _d438_bak values(?,?,?)', (r['id'], r['old'], r['new']))
        cur.execute('update questions set stem=? where id=?', (r['new'], r['id']))
    con.commit()
    print('已写库', cur.execute('select count(*) from _d438_bak').fetchone()[0])
