# -*- coding: utf-8 -*-
"""D444 第二轮：放宽表格定位（首格为空 / 首格不在段尾）"""
import re
import sqlite3
import sys

import docx

APPLY = '--apply' in sys.argv
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IMG = re.compile(u'【IMG:[^】]*】')
SUP = {u'0': u'⁰', u'1': u'¹', u'2': u'²', u'3': u'³', u'4': u'⁴', u'5': u'⁵'}


def cell_variant(c, stem):
    if c and c not in stem:
        for i in range(len(c) - 1, 0, -1):
            if c[i].isdigit() and c[i] in SUP:
                cand = c[:i] + SUP[c[i]] + c[i + 1:]
                if cand in stem:
                    return cand
    return c


def rebuild(stem, path):
    if '|' not in stem:
        return None, 'no pipe'
    try:
        d = docx.Document(path)
    except Exception:
        return None, 'open fail'
    tables = []
    for t in d.tables:
        rows = [[c.text.strip() for c in r.cells] for r in t.rows]
        if rows and all(len(r) == len(rows[0]) and len(r) >= 2 for r in rows):
            tables.append(rows)
    fp, lp = stem.index('|'), stem.rindex('|')
    before, after = stem[:fp].rstrip(), stem[lp + 1:].lstrip()
    best, score_best = None, 0
    for rows in tables:
        body = rows[0][1:]
        sc = sum(1 for c in body if c and c in stem)
        if sc < max(1, len(body) // 2):
            continue
        c0 = rows[0][0]
        if c0 and c0 not in before[-30:]:
            # 首格为空 或 不在段尾（第二轮回退：允许段尾带 1 个词）
            if c0 and not before.endswith(c0) and (len(before) - before.rfind(c0) > 12 if c0 in before else True):
                continue
        if sc > score_best:
            best, score_best = rows, sc
    if not best:
        return None, 'unmatched'
    c0 = best[0][0]
    pref = before
    if c0:
        pos = before.rfind(c0)
        if pos >= 0:
            pref = before[:pos].rstrip()
    lastcell = best[-1][-1]
    want = re.sub(u'[^0-9A-Za-z\\u4e00-\\u9fff]', '', lastcell)
    i, got = 0, ''
    while i < len(after) and len(got) < len(want):
        m = IMG.match(after, i)
        if m:
            i = m.end()
            continue
        ch = after[i]
        if ch in u' \u3000．.－-，,':
            i += 1
            continue
        got += ch
        i += 1
    if want and any(ch.isdigit() for ch in got) and want.startswith(got):
        after = after[i:].lstrip()
    fixed = []
    for r in best:
        cells = []
        for c in r:
            c = cell_variant(c, stem)
            if re.fullmatch(u'0[0-9]{2}', c) and IMG.search(stem):
                c = u'0.' + c[1:]
            cells.append(c)
        fixed.append(cells)
    for r in fixed:
        vals = [c for c in r if c]
        if len(vals) != len(set(vals)):
            return None, 'merged cell'
    if any('|' in c for r in fixed for c in r):
        return None, 'cell pipe'
    if after and not (after[0].isalnum() or after[0] in u'（('):
        return None, 'after junk'
    tbl = '\n'.join(' | '.join(cells) for cells in fixed)
    new = (pref + '\n\n' + tbl + '\n\n' + after).strip() if pref else (tbl + '\n\n' + after).strip()
    if '|' in pref or '|' in after:
        return None, 'ctx pipe'
    for m in IMG.findall(stem):
        if m not in new and not re.search(u'[0-9][ \\u3000]*' + re.escape(m) + u'[ \\u3000]*[0-9]', stem):
            return None, 'would drop img'
    return new, 'ok'


rows = cur.execute("select q.id,q.stem,q.pickable,r.path from questions q join resources r on r.id=q.resource_id "
                   "where q.stem like '%|%' and r.path like '%.docx'").fetchall()
ok, reasons = [], {}
for r in rows:
    s = r['stem'] or ''
    if '\n' in s or len(re.findall(u'[|｜]', s)) < 3:
        continue
    new, why = rebuild(s, r['path'])
    if new and new != s:
        ok.append((r['id'], r['pickable'], s, new))
    elif not new:
        reasons[why] = reasons.get(why, 0) + 1
print('第二轮可重建', len(ok), '题，在池', sum(1 for x in ok if x[1] == 1))
for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:5]:
    print('   跳过', k, v)
for x in ok[:5]:
    print('  #%s\n    旧 %r\n    新 %r' % (x[0], x[2][:100], x[3][:150]))
if APPLY:
    cur.execute('drop table if exists _d444_b2_bak')
    cur.execute('create table _d444_b2_bak(id integer primary key, stem_old text, stem_new text)')
    n = 0
    for qid, pick, old, new in ok:
        cur.execute('insert or replace into _d444_b2_bak values(?,?,?)', (qid, old, new))
        cur.execute('update questions set stem=? where id=?', (new, qid))
        n += 1
    con.commit()
    print('第二轮写库', n, '题')
con.close()
