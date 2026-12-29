# -*- coding: utf-8 -*-
import os, sys, sqlite3, random
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass\tools')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
import textkit

con = sqlite3.connect(r'file:E:\jin\netclass\data\app.db?mode=ro', uri=True); con.row_factory = sqlite3.Row
rids = [x[0] for x in con.execute("""
    SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE """ + a2.G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0
    ORDER BY q.resource_id""")]
random.seed(3)
cnt = 0
for rid in random.sample(rids, 80):
    r = con.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
    try:
        lines, _ = textkit.extract_text_lines(r['path'], None, 'dbg')
    except Exception:
        continue
    zi, how = a2.find_zone(lines)
    blocks = a2.inline_blocks(lines) if zi is None else a2.answer_blocks(lines, zi)
    if not blocks:
        continue
    qs = con.execute('SELECT id,seq,qtype,stem FROM questions WHERE resource_id=? AND pickable=1 AND has_answer=0 ORDER BY seq,id', (rid,)).fetchall()
    smap, _ = a2.align_by_stem(blocks, qs)
    for q in qs[:6]:
        got = smap.get(q['seq'])
        if not got:
            continue
        tail = a2.tail_after_stem(got[1], q['stem'])
        ans = a2.pick_answer(tail, q['qtype'], '')
        if ans:
            continue
        print('卷%d seq%s %s | 尾部=%r' % (rid, q['seq'], q['qtype'], (tail or '')[:120].replace('\n', ' ')))
        cnt += 1
        break
    if cnt >= 5:
        break