# -*- coding: utf-8 -*-
"""D264：打印指定卷里原卷对不上的题（cov<0.6），看是不是图题/公式题"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, origcheck as OC, textkit, map_paper as MP

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
TMP = os.path.join(ROOT, 'data', 'media', '_d264tmp')
P.MEDIA_DIR = TMP
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row

for rid in (45523, 27633, 732928):
    r = con.execute('SELECT id,name,path,subject,is_answer_key FROM resources WHERE id=?', (rid,)).fetchone()
    tgt = dict(r)
    res = P.parse_resource(dict(tgt))
    qs = res[1]
    lines, _ = textkit.extract_text_lines(tgt['path'], TMP, 'bad_%d' % rid)
    blocks = OC.paper_blocks(lines)
    pairs = MP.align(qs, blocks)
    cov = {id(q): (n, c) for q, n, c in pairs}
    print('\n=== %s %s 题%d 题块%d ===' % (rid, (r['name'] or '')[:36], len(qs), len(blocks)))
    for q in qs:
        n, c = cov.get(id(q), (None, 0.0))
        if c < OC.MINCOV:
            print('  seq%-3d num%-4s paper%-4s cov%.2f  %s' % (q['seq'], q.get('_num'), n, c,
                                                             (q.get('stem') or '')[:60].replace('\n', ' ')))
