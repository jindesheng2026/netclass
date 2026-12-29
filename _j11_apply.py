# -*- coding: utf-8 -*-
"""D443 执行：A 题干错切重建 · B 根号被抽平还原 / 不可复原出池"""
import json
import re
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
import textkit

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

cur.execute('drop table if exists _d443_bak')
cur.execute('create table _d443_bak(id integer, field text, old text, new text, kind text, primary key(id, field))')
IMG = re.compile(u'【IMG:[^】]*】')


def split_opts(line):
    ms = list(re.finditer(u'([ABCD])[．.、]', line))
    if len(ms) < 4:
        return None
    out = []
    for i, m in enumerate(ms[:4]):
        s = m.end()
        e = ms[i + 1].start() if i + 1 < len(ms) else len(line)
        out.append(re.sub(u'[ \\u3000]', '', line[s:e]).strip())
    return out


# ---------- A：题干被切进选项首项 ----------
qid = 1742895
r = cur.execute('select stem,options,answer,images,resource_id from questions where id=?', (qid,)).fetchone()
opts = json.loads(r['options'] or '[]')
path = cur.execute('select path from resources where id=?', (r['resource_id'],)).fetchone()[0]
lines = textkit.extract_text_lines(path, media_dir=None, prefix='x')
lines = lines[0] if isinstance(lines, tuple) else lines
src = next((l for l in lines if u'闭合电路' in l), None)
opts_line = next((l for l in lines if u'1A' in l and u'A．' in l), None)
nopts = split_opts(opts_line) if opts_line else None
print('A 源题干: %r' % (src[:120] if src else None))
print('A 源选项: %r -> %r' % (opts_line, nopts))
if src and nopts and len(nopts) == 4:
    stem_new = re.sub(u'^【[^】]*】', '', src).strip()
    imgs = [m for m in IMG.findall(r['stem'] or '')]
    if imgs:
        stem_new = stem_new + '\n' + '\n'.join(imgs)
    ans = (r['answer'] or '').strip()
    old_map = dict(zip('ABCD', opts))
    new_map = dict(zip('ABCD', nopts))
    print('   答案 %s：旧=%r 新=%r' % (ans, old_map.get(ans), new_map.get(ans)))
    if old_map.get(ans) == new_map.get(ans):
        cur.execute('insert into _d443_bak values(?,?,?,?,?)', (qid, 'stem', r['stem'], stem_new, 'A'))
        cur.execute('insert into _d443_bak values(?,?,?,?,?)', (qid, 'options', r['options'], json.dumps(nopts, ensure_ascii=False), 'A'))
        cur.execute('update questions set stem=?, options=? where id=?', (stem_new, json.dumps(nopts, ensure_ascii=False), qid))
        print('   ✔ A 已重建')
    else:
        print('   !! 答案对不上，跳过')

# ---------- B：根号被抽平 ----------
RAD = re.compile(u'^([−-]?[0-9]+)[ \\u3000]([1-9])$')
STEMR2 = re.compile(u'([+\\-−])[ \\u3000]([1-9])(?![0-9])')
rows = cur.execute("select id,stem,options,pickable from questions where qtype='choice'").fetchall()
fixed, dumped = [], []
for r in rows:
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) != 4:
        continue
    if sum(1 for o in opts if RAD.match((o or '').strip())) < 2:
        continue
    if not STEMR2.search(r['stem'] or ''):
        continue
    nopts = []
    for o in opts:
        o = (o or '').strip()
        m = RAD.match(o)
        nopts.append((m.group(1) + u'√' + m.group(2)) if m else o)
    stem = STEMR2.sub(u'\\1√\\2', r['stem'] or '')
    nsqrt = stem.count(u'√')
    hopeless = nsqrt >= 2 and u'²' not in stem and u'√(' not in stem
    if hopeless:
        dumped.append(r['id'])
        continue
    fixed.append(r['id'])
    cur.execute('insert into _d443_bak values(?,?,?,?,?)', (r['id'], 'stem', r['stem'], stem, 'B'))
    cur.execute('insert into _d443_bak values(?,?,?,?,?)', (r['id'], 'options', r['options'], json.dumps(nopts, ensure_ascii=False), 'B'))
    cur.execute('update questions set stem=?, options=? where id=?', (stem, json.dumps(nopts, ensure_ascii=False), r['id']))
print('\nB 修好 %d 题；结构不可复原出池 %d 题：%s' % (len(fixed), len(dumped), sorted(dumped)[:12]))
for d in dumped:
    cur.execute('insert or replace into manual_block(qid, reason, ts) values(?,?,?)', (d, u'D443 根式结构不可复原（√与被开方式丢失）', '2026-12-15'))
con.commit()
print('A 修复后 #1742895:')
r = cur.execute('select stem,options from questions where id=1742895').fetchone()
print('  stem=%r\n  opts=%r' % (r['stem'][:140], r['options']))
con.close()
