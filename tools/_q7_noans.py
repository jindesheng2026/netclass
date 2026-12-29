# -*- coding: utf-8 -*-
"""量化：被判 noanswer 的卷里，有多少文件名/内容明确带答案"""
import sqlite3, os, collections
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
PAT = r'D:\资料库\01 教学资源\初中\七年级\数学%'
rows = [dict(r) for r in c.execute("select id,name,parse_msg,quality from resources where path like ? and parse_status='noanswer'", (PAT,))]
import re
NAME_HAS = re.compile(r'答案|解析|详解|参考答案|含答案|答案版|答案与')
hit = [r for r in rows if NAME_HAS.search(r['name'])]
print('noanswer 卷 %d，其中名字里就写"答案/解析"的 %d 卷（%.0f%%）' % (len(rows), len(hit), len(hit) * 100.0 / max(len(rows), 1)))
cnt = collections.Counter(re.sub(r'\d+', 'N', r['parse_msg'] or '')[:40] for r in rows)
for k, v in cnt.most_common(4):
    print('  %4d %s' % (v, k))
print('\n样例（名字有答案但判无答案）:')
for r in hit[:6]:
    print('  %s | %s' % (r['name'][:52], (r['parse_msg'] or '')[:46]))
