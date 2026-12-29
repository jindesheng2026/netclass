# -*- coding: utf-8 -*-
"""看卷内两份正文的结构：影子解析后按题号打印题干前 36 字 + 有无【分析】"""
import sys, os, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

RID = int(sys.argv[1]) if len(sys.argv) > 1 else 732806
P.MEDIA_DIR = r'E:\jin\netclass\data\media\_d262tmp'
os.makedirs(P.MEDIA_DIR, exist_ok=True)
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
r = dict(con.execute('SELECT id,name,path,subject FROM resources WHERE id=?', (RID,)).fetchone())
st, qs, msg = P.parse_resource(r)[:3]
print('%s %s -> %d 题 %s' % (RID, r['name'][:40], len(qs), msg))
for q in qs:
    s = re.sub(r'\s+', ' ', (q.get('stem') or ''))[:36]
    print('  seq%-3s %-7s A=%-5r 分析%s  %s' % (q.get('seq'), q.get('qtype'),
                                                (q.get('answer') or '')[:3], 'Y' if q.get('analysis') else '-', s))
