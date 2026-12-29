# -*- coding: utf-8 -*-
u"""导出切碎型待处理清单 CSV"""
import os, sys, sqlite3, json, csv
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,seq,stem,options FROM questions WHERE pickable=1 "
                 "AND substr(replace(stem,' ',''),1,2)='A、'").fetchall()
out = []
for r in rows:
    try:
        o = json.loads(r['options'] or '[]')
    except Exception:
        o = []
    if not isinstance(o, list) or not o:
        continue
    o0 = str(o[0]).replace(' ', '')
    if o0[:1] in (u'B', u'C') and len(o0) > 6:
        out.append([r['id'], r['resource_id'], r['seq'], (r['stem'] or '').replace('\n', ' ')[:90],
                    ' / '.join(str(x)[:24] for x in o[:4])])
fp = os.path.join(ROOT, 'data', 'export', u'CUT_AB切碎待处理_20261211.csv')
with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'题号', u'试卷', u'序号', u'题干', u'选项'])
    w.writerows(out)
print(u'写出 %s，%d 条' % (fp, len(out)))
