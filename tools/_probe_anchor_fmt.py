# -*- coding: utf-8 -*-
"""查「锚点识别失败」的卷，题号到底是什么格式"""
import sqlite3, sys, pymupdf
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect(DB); con.row_factory = sqlite3.Row

for rid in (732487, 34930, 41823, 732920):
    r = con.execute('SELECT id,name,path FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n=== %s %s ===' % (rid, r['name'][:40]))
    try:
        doc = pymupdf.open(r['path'])
    except Exception as e:
        print('  打开失败', e); continue
    pg = doc[1] if len(doc) > 2 else doc[0]
    ws = [w for w in pg.get_text('words') if w[0] < 170]
    ws.sort(key=lambda w: (round(w[1]), w[0]))
    print('  第2页左侧词 %d 个，前 24：' % len(ws))
    print('   ' + ' | '.join(w[4].strip() for w in ws[:24]))
    print('  x0 分布:', [round(w[0]) for w in ws[:12]])
    q1 = con.execute('SELECT seq,stem FROM questions WHERE resource_id=? ORDER BY seq LIMIT 2', (rid,)).fetchall()
    for q in q1:
        print('  库seq%-3d %r' % (q['seq'], (q['stem'] or '')[:60]))
    doc.close()
