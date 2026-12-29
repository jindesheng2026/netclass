# -*- coding: utf-8 -*-
"""D444 表格重建：用源 docx 表格还原题干结构（dry-run 默认）"""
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
SUPMAP = {u'0': u'⁰', u'1': u'¹', u'2': u'²', u'3': u'³', u'4': u'⁴'}


def cell_variant(c, stem):
    """把被拍平的上标找回来：ax2 → ax²"""
    if c and c not in stem:
        for i in range(len(c) - 1, 0, -1):
            if c[i].isdigit() and c[i] in SUP:
                cand = c[:i] + SUP[c[i]] + c[i + 1:]
                if cand in stem:
                    return cand
    return c


SUP = {u'0': u'⁰', u'1': u'¹', u'2': u'²', u'3': u'³', u'4': u'⁴', u'5': u'⁵'}


def rebuild(stem, path):
    if '|' not in stem:
        return None, '无竖线'
    try:
        d = docx.Document(path)
    except Exception as e:
        return None, 'open失败'
    tables = []
    for t in d.tables:
        rows = [[c.text.strip() for c in r.cells] for r in t.rows]
        if rows and all(len(r) == len(rows[0]) and len(r) >= 2 for r in rows):
            tables.append(rows)
    first_pipe, last_pipe = stem.index('|'), stem.rindex('|')
    before = stem[:first_pipe].rstrip()
    after = stem[last_pipe + 1:].lstrip()
    best, bestscore = None, 0
    for rows in tables:
        c0 = rows[0][0]
        if not c0 or not before.endswith(c0):
            continue
        score = sum(1 for c in rows[0][1:] if c and c in stem)
        if score >= max(1, (len(rows[0]) - 1) // 2) and score > bestscore:
            best, bestscore = rows, score
    if not best:
        return None, '未匹配表格'
    c0 = best[0][0]
    pref = before[:len(before) - len(c0)].rstrip()
    # 尾格：按数字序列对齐，跳过空格与图片标记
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
    # 单元格还原（上标 + 小数点）
    fixed = []
    for r in best:
        cells = []
        for c in r:
            c = cell_variant(c, stem)
            if re.fullmatch(u'0[0-9]{2}', c) and IMG.search(stem):
                c = u'0.' + c[1:]
            cells.append(c)
        fixed.append(cells)
    if any('|' in c for r in fixed for c in r):
        return None, '单元格含竖线'
    tbl = '\n'.join(' | '.join(cells) for cells in fixed)
    new = (pref + '\n\n' + tbl + '\n\n' + after).strip() if pref else (tbl + '\n\n' + after).strip()
    if '|' in pref or '|' in after:
        return None, '前后文仍有竖线'

    dropped = [m for m in IMG.findall(stem) if m not in new]
    for m in dropped:
        name = m[5:-1] if m.startswith(u'【IMG:') else m
        if not re.search(u'[0-9][ \u3000]*' + re.escape(m) + u'[ \u3000]*[0-9]', stem):
            return None, '会丢图'
    return new, 'ok'


rows = cur.execute("select q.id,q.stem,q.pickable,r.id rid,r.path from questions q join resources r on r.id=q.resource_id "
                   "where q.stem like '%|%' and r.path like '%.docx'").fetchall()
print('候选 docx 题', len(rows))
ok, reasons = [], {}
for r in rows:
    s = r['stem'] or ''
    if '\n' in s or len(re.findall(u'[|｜]', s)) < 3:
        continue
    new, why = rebuild(s, r['path'])
    if new:
        ok.append((r['id'], r['pickable'], s, new))
    else:
        reasons[why] = reasons.get(why, 0) + 1
print('可重建', len(ok), '题，在池', sum(1 for x in ok if x[1] == 1))
for k, v in sorted(reasons.items(), key=lambda kv: -kv[1])[:6]:
    print('   跳过', k, v)
for x in ok[:6]:
    print('  #%s\n    旧 %r\n    新 %r' % (x[0], x[2][:110], x[3][:160]))

if APPLY:
    cur.execute('drop table if exists _d444_bak')
    cur.execute('create table _d444_bak(id integer primary key, stem_old text, stem_new text)')
    n = 0
    for qid, pick, old, new in ok:
        if old == new:
            continue
        cur.execute('insert or replace into _d444_bak values(?,?,?)', (qid, old, new))
        cur.execute('update questions set stem=? where id=?', (new, qid))
        n += 1
    con.commit()
    print('写库', n, '题')
con.close()

