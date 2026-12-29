# -*- coding: utf-8 -*-
"""应用 v4 的 103 条 + 补 5 条「答案为 0」的真答案位，全部备份。"""
import sqlite3, re, json, datetime

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB, timeout=900)
c.execute('PRAGMA busy_timeout=900000')
cur = c.cursor()
cur.execute('CREATE TABLE IF NOT EXISTS _o26_bak(id INTEGER, field TEXT, old TEXT, new TEXT, ts TEXT)')

ok = json.load(open(r'E:\jin\netclass\data\_o24_ok.json', encoding='utf-8'))
ts = datetime.datetime.now().isoformat(' ', 'seconds')
applied, skipped = 0, []
for it in ok:
    qid, ns = it['qid'], it['new_stem']
    row = cur.execute('select stem from questions where id=?', (qid,)).fetchone()
    if not row:
        skipped.append((qid, 'gone'))
        continue
    old = row[0]
    if '\u3000' in old.split('＝')[-1][:3] and ns == old:
        skipped.append((qid, 'already'))
        continue
    cur.execute('insert into _o26_bak values(?,?,?,?,?)', (qid, 'stem', old, ns, ts))
    cur.execute('update questions set stem=? where id=?', (ns, qid))
    applied += 1

# 答案 0 的真答案位：等号前 40 字内有「则/那么」
extra = []
for qid in (1719452, 1735044, 2182807, 2188883, 2189563):
    row = cur.execute('select stem,answer from questions where id=?', (qid,)).fetchone()
    if not row:
        continue
    stem, ans = row
    num = re.sub(r'[^0-9.]', '', (ans or '').replace('．', ''))
    m = re.search(r'＝(\s*)' + re.escape(num) + r'(\s*)([．。\.]?)\s*$', stem, re.M)
    if not m:
        skipped.append((qid, 'zero no match'))
        continue
    pre = stem[max(0, m.start() - 40):m.start()]
    if not re.search(r'则|那么', pre):
        skipped.append((qid, 'zero no 则'))
        continue
    ns = stem[:m.start()] + '＝\u3000' + m.group(3) + stem[m.end():]
    cur.execute('insert into _o26_bak values(?,?,?,?,?)', (qid, 'stem', stem, ns, ts))
    cur.execute('update questions set stem=? where id=?', (ns, qid))
    applied += 1
    extra.append(qid)

c.commit()
print('applied', applied, 'extra', extra, 'skipped', len(skipped))
for s in skipped[:10]:
    print('  skip', s)

# 校验：备份行数 & 当前 stem 已无该答案位
bad = 0
for qid in [it['qid'] for it in ok] + extra:
    stem, ans = cur.execute('select stem,answer from questions where id=?', (qid,)).fetchone()
    core = (ans or '').strip()
    num = re.match(r'^([0-9]+(?:\.[0-9]+)?)', core)
    if num and re.search(r'＝\s*' + re.escape(num.group(1)) + r'\s*(°|度|cm|m|元|人|个)[．。\.]?\s*$', stem):
        bad += 1
print('still leaking in applied set:', bad)
