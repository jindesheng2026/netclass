# -*- coding: utf-8 -*-
"""剩余数理化待解析盘点：只留严格试卷（文档类、非教辅/讲义/扫描）"""
import os, sys, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import db
from tools.scan_jiaofu import why

con = db.connect(); c = db.db()
rows = db.qall("""select id,path,name,ext,subject,parse_status,question_count,answer_count
                   from resources
                   where path like 'E:\\BaiduNetdiskDownload\\初中整理266%'
                     and parse_status in ('pending','failed')
                   """)
DOC = ('.doc', '.docx', '.pdf')
SUBJ = ('数学', '物理', '化学')
stat = {}
left = []
for r in rows:
    d = dict(zip(['id','path','name','ext','subject','parse_status','question_count','answer_count'], r))
    ext = (d['ext'] or os.path.splitext(d['path'] or '')[1]).lower()
    if ext not in DOC:
        stat['非文档'] = stat.get('非文档', 0) + 1
        continue
    if (d['subject'] or '') not in SUBJ:
        stat['非数理化'] = stat.get('非数理化', 0) + 1
        continue
    t = why(d['path'], d['name'])
    if t:
        stat['教辅/非试卷:' + t] = stat.get('教辅/非试卷:' + t, 0) + 1
        continue
    # 严格试卷：文件名要像一套卷
    left.append(d)
from collections import Counter
print('原 pending/failed:', len(rows))
for k, v in sorted(stat.items(), key=lambda x: -x[1]):
    print('  %-28s %d' % (k, v))
print('严格数理化文档试卷待解析:', len(left))
print('  按科目:', dict(Counter(x['subject'] for x in left)))
print('  按扩展:', dict(Counter((x['ext'] or '').lower() for x in left)))
print('  按状态:', dict(Counter(x['parse_status'] for x in left)))
