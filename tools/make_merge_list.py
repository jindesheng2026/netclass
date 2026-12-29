# -*- coding: utf-8 -*-
"""把物理+数学待解析卷合成一份清单，并合并两边的断点记录，便于一个进程池统一调度。

  python tools/make_merge_list.py
"""
import csv, json, os, sqlite3
from collections import Counter

ROOT = r'E:\jin\netclass'
db = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
db.row_factory = sqlite3.Row

rows = db.execute("""select id,name,path,ext,size from resources
    where subject in ('物理','数学') and parse_status='pending'
      and ext in ('.doc','.docx','.pdf') order by ext, id""").fetchall()

out = os.path.join(ROOT, 'data', '待解析_理化合.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['id', 'name', 'path', 'ext', 'size'])
    for r in rows:
        w.writerow([r['id'], r['name'], r['path'], r['ext'], r['size'] or 0])

# 合并断点
done_out = os.path.join(ROOT, 'data', '_batch_done_待解析_理化合.jsonl')
keep = {}
for tag in ('物理', '数学'):
    p = os.path.join(ROOT, 'data', '_batch_done_待解析_%s.jsonl' % tag)
    if not os.path.exists(p):
        continue
    for line in open(p, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get('status') in ('write_fail', 'failed') and r.get('nq') == 0:
            continue  # 失败的留给这轮重跑
        keep[r['id']] = r
with open(done_out, 'w', encoding='utf-8') as fh:
    for r in keep.values():
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')

print('合并清单 %d 卷 %s' % (len(rows), dict(Counter(r['ext'] for r in rows))))
print('沿用断点 %d 条 -> %s' % (len(keep), done_out))
