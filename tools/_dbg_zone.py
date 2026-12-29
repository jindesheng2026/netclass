# -*- coding: utf-8 -*-
import os, sys, re, sqlite3, random
os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass\tools')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)
import textkit, parser as P

con = sqlite3.connect(r'file:E:\jin\netclass\data\app.db?mode=ro', uri=True); con.row_factory = sqlite3.Row
rids = [x[0] for x in con.execute("""
    SELECT DISTINCT q.resource_id FROM questions q JOIN resources r ON r.id=q.resource_id
    WHERE """ + a2.G + """ AND q.pickable=1 AND q.has_answer=0 AND COALESCE(r.answer_count,0)>0
    ORDER BY q.resource_id""")]
random.seed(11); sample = random.sample(rids, 60)
shown = 0
for rid in sample:
    r = con.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    try:
        lines, _ = textkit.extract_text_lines(r['path'], None, 'dbg')
    except Exception as e:
        continue
    zi, how = a2.find_zone(lines)
    if how != 'no_zone':
        continue
    nq = con.execute('SELECT COUNT(*) FROM questions WHERE resource_id=? AND pickable=1', (rid,)).fetchone()[0]
    hits = [i for i, ln in enumerate(lines) if '答案' in (ln or '')][:4]
    print('== 卷%d 题%d 行%d %s' % (rid, nq, len(lines), (r['name'] or '')[:34]))
    for i in hits:
        print('   含答案@%d: %r' % (i, (lines[i] or '')[:60]))
    print('   末15行:', [ (l or '')[:40] for l in lines[-15:] ][:15])
    shown += 1
    if shown >= 4:
        break