# -*- coding: utf-8 -*-
"""诊断：影子解析后打印 seq / 卷面题号 / 覆盖率，看严格对应为什么不过"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P, textkit, re

P.MEDIA_DIR = r'E:\jin\netclass\data\media\_d263tmp'
os.makedirs(P.MEDIA_DIR, exist_ok=True)
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
for rid in [int(x) for x in sys.argv[1:]]:
    v = dict(con.execute('SELECT id,name,path,subject FROM resources WHERE id=?', (rid,)).fetchone())
    st, qs, msg = P.parse_resource(v)[:3]
    print('\n%s %s' % (rid, v['name'][:44]))
    for q in qs:
        print('  seq%-4s _num%-5s 卷面%-5s cov%.2f  %s' % (q.get('seq'), q.get('_num'), q.get('_paper_no'),
                                                 q.get('_cov', 0.0), (q.get('stem') or '')[:24]))
    lines, _ = textkit.extract_text_lines(v['path'], P.MEDIA_DIR, 'd%d' % rid)
    nums = [int(m.group(1)) for m in (re.match(r'^(\d{1,3})\s*[．.、]\s*(?=[^\d])', (t or '').strip()) for t in lines) if m]
    print('  原文题号序列前40: %s' % nums[:40])
