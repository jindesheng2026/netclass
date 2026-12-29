# -*- coding: utf-8 -*-
"""统计「初中整理266」这批资料的入库与待处理情况。"""
import sqlite3, collections, os

SRC = r'E:\BaiduNetdiskDownload\初中整理266'
db = sqlite3.connect(r'E:\jin\netclass\data\app.db')
db.row_factory = sqlite3.Row

rows = db.execute("""select subject, parse_status, category, count(*) n
    from resources where path like ? group by 1,2,3""", (SRC + '%',)).fetchall()
bys = collections.defaultdict(lambda: collections.Counter())
byst = collections.defaultdict(lambda: collections.Counter())
byc = collections.defaultdict(lambda: collections.Counter())
for r in rows:
    bys[r['subject'] or '(空)'][r['parse_status']] += r['n']
    byst[r['subject'] or '(空)'][r['category'] or '(空)'] += r['n']
print('这批资料在库的卷数：')
for s, c in sorted(bys.items(), key=lambda x: -sum(x[1].values())):
    print('  %-6s 合计 %6d  %s' % (s, sum(c.values()), dict(c)))
print()
for s in ('物理', '数学', '化学'):
    print(s, '类别:', dict(byst[s].most_common(8)))

# 源目录里各科目文件数（只看常见文档）
exts = ('.doc', '.docx', '.pdf')
cnt = collections.Counter()
for root, dirs, files in os.walk(SRC):
    rel = os.path.relpath(root, SRC).split(os.sep)
    if len(rel) < 1:
        continue
    top = rel[0]
    for f in files:
        if f.lower().endswith(exts):
            cnt[top] += 1
print('\n源目录各顶层文件夹的文档数（去重前）:')
for k, v in cnt.most_common():
    print('  %-12s %d' % (k, v))
