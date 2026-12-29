# -*- coding: utf-8 -*-
import os, sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
import textkit

con = sqlite3.connect(r'file:E:\jin\netclass\data\app.db?mode=ro', uri=True)
con.row_factory = sqlite3.Row
rid = int(sys.argv[1]); show = int(sys.argv[2]) if len(sys.argv) > 2 else 6
mode, fills, info = a2.plan_for_rid(con, rid)
print('mode', mode, info)
r = con.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()
lines, _ = textkit.extract_text_lines(r['path'], None, 'dbg')
zi, _how = a2.find_zone(lines)
blocks = a2.answer_blocks(lines, zi)
qs = con.execute('SELECT id,seq,qtype,stem,answer,has_answer FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq,id', (rid,)).fetchall()
stemmap, _ = a2.align_by_stem(blocks, qs)
print('--- 已填答案 vs 重新抽取（前 %d 条）---' % show)
k = 0
for q in qs:
    if not q['has_answer']:
        continue
    got = stemmap.get(q['seq'])
    mine = a2.pick_answer(a2.tail_after_stem(got[1], q['stem']), q['qtype'], '') if got else None
    print('seq%-4s 现有=%r' % (q['seq'], (q['answer'] or '')[:46]))
    print('        重抽=%r' % ((mine or '')[:46],))
    k += 1
    if k >= show:
        break