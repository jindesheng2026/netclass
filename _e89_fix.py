# -*- coding: utf-8 -*-
"""D438 指数拍平修复：回原卷核脚本位置，只还原源文本里就是上标的

用法：python _e89_fix.py [--apply]
"""
import os
import re
import sys
import json
import time
import sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit

SUP = dict(zip(u'0123456789', u'⁰¹²³⁴⁵⁶⁷⁸⁹'))
SUB = dict(zip(u'0123456789', u'₀₁₂₃₄₅₆₇₈₉'))
IMG_TAG = re.compile(u'【(?:IMG|FIG):[^】]*】')
APPLY = '--apply' in sys.argv

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

hits = json.load(open(r"E:\jin\netclass\data\export\_d438_hits.json", encoding='utf-8'))
print('候选', len(hits))

by_rid = {}
for h in hits:
    by_rid.setdefault(h['rid'], []).append(h)

def norm_ws(s):
    return re.sub(u'[ \t\u3000]+', u' ', (s or '')).strip()

def pre_of(stem, letter, num, span):
    """DB 里 letter+num 前面 8 个字符（已压空白）"""
    s = norm_ws(IMG_TAG.sub(' ', stem))
    i = s.find(letter + num)
    if i < 0:
        return None
    return s[max(0, i - 9):i]


res = []
t0 = time.time()
done = 0
for rid, hs in by_rid.items():
    row = cur.execute('select id,path,name,ext,subject,grade from resources where id=?', (rid,)).fetchone()
    if not row:
        continue
    p = row['path']
    if not p or not os.path.exists(p):
        res.append({'rid': rid, 'why': '源文件不在', 'path': p})
        continue
    try:
        out = textkit.extract_text_lines(p, prefix='r')
        lines = out[0] if isinstance(out, tuple) else out
    except Exception as e:
        res.append({'rid': rid, 'why': '抽取失败 %s' % e})
        continue
    src = norm_ws(' '.join(lines))
    done += 1
    if done % 40 == 0:
        print('  卷 %d/%d  %.0fs' % (done, len(by_rid), time.time() - t0), flush=True)
    for h in hs:
        letter, num = h['letter'], h['num']
        q = cur.execute('select stem from questions where id=?', (h['id'],)).fetchone()
        if not q:
            continue
        stem = q['stem'] or ''
        pre = pre_of(stem, letter, num, None)
        if pre is None:
            res.append({'id': h['id'], 'why': '题干里找不到'})
            continue
        sup_tok = letter + ''.join(SUP[c] for c in num)
        sub_tok = letter + ''.join(SUB[c] for c in num)
        verdict = None
        for tok, kind in ((sup_tok, 'sup'), (sub_tok, 'sub'), (letter + num, 'plain')):
            for m in re.finditer(re.escape(tok), src):
                back = norm_ws(src[max(0, m.start() - 12):m.start()])
                if back.endswith(pre):
                    verdict = kind
                    break
            if verdict:
                break
        if verdict == 'sup':
            # 只替换这一处的 letter+num
            s = stem
            i = s.find(letter + num)
            new = s[:i] + sup_tok + s[i + len(letter + num):]
            res.append({'id': h['id'], 'rid': rid, 'kind': 'sup', 'old': s, 'new': new,
                        'ctx': h['ctx']})
        else:
            res.append({'id': h['id'], 'rid': rid, 'kind': verdict or 'notfound', 'ctx': h['ctx']})

json.dump(res, open(r"E:\jin\netclass\data\export\_d438_plan.json", 'w', encoding='utf-8'),
          ensure_ascii=False)
import collections
print('\n判型：', collections.Counter(x.get('kind') for x in res).most_common())
print('源文件问题：', collections.Counter(x['why'] for x in res if x.get('why')).most_common(5))

sup = [x for x in res if x.get('kind') == 'sup']
print('可还原（源头是上标）', len(sup))
for x in sup[:10]:
    print('  #%s  %s' % (x['id'], (x['new'] or '')[:70]))

if APPLY and sup:
    cur.execute('drop table if exists _d438_bak')
    cur.execute('create table _d438_bak(id integer primary key, stem_old text, stem_new text)')
    for x in sup:
        cur.execute('insert into _d438_bak values(?,?,?)', (x['id'], x['old'], x['new']))
        cur.execute('update questions set stem=? where id=?', (x['new'], x['id']))
    con.commit()
    print('已写库', cur.execute('select count(*) from _d438_bak').fetchone()[0])
