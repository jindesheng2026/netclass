# -*- coding: utf-8 -*-
"""核查 few_bad 卷里对不上的题：是真错还是判据漏"""
import sqlite3, os, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import origcheck as oc
import origmatch as om

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row

for rid in (743404, 743411):
    r = con.execute("SELECT path,name,subject FROM resources WHERE id=?", (rid,)).fetchone()
    qs = [dict(x) for x in con.execute(
        "SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
    subsup = False
    import textkit
    lines, _ = textkit.extract_text_lines(r['path'], None, 'chk', subsup=subsup)
    blocks = oc.paper_blocks(lines)
    full = om.norm(''.join((l or '') for l in lines))
    print('=== 卷%d %s 题%d 块%d' % (rid, (r['name'] or '')[:30], len(qs), len(blocks)))
    bad = 0
    for q in qs:
        v, a, n = om.judge(q, blocks, full)
        if v != 'ok':
            bad += 1
            if bad <= 4:
                print('  ✗ seq%s %s %s' % (q['seq'], v, n))
                print('     题:', repr((q['stem'] or '')[:110]))
    print('  对不上', bad, '/', len(qs))