# -*- coding: utf-8 -*-
"""把严格批里 failed 的真试卷挑出来重跑；「答题纸」这类直接标 skipped 不入库"""
import csv, os, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db
db.connect()
rows = list(csv.DictReader(open(os.path.join(ROOT, 'data', '待解析_数理化_严格.csv'), encoding='utf-8-sig')))
ids = [int(r['id']) for r in rows]
ph = ','.join('?' * len(ids))
fails = db.qall("select id,name,path,ext,size,subject from resources where id in (%s) and parse_status='failed'" % ph, ids)
keep, drop = [], []
for r in fails:
    nm = r['name'] or ''
    if '答题纸' in nm or '答题卡' in nm:
        drop.append(r)
    else:
        keep.append(r)
print('failed 共 %d：重跑 %d，标 skipped %d' % (len(fails), len(keep), len(drop)))
for r in drop:
    db.execute("update resources set parse_status='skipped', parse_msg='答题纸/答题卡，非试卷', internal_only=1 where id=?", (r['id'],))
for r in keep:
    print('  %-7s %-4s %s' % (r['id'], r['subject'], (r['name'] or '')[:56]))
out = os.path.join(ROOT, 'data', '待解析_数理化_重试.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['id', 'name', 'path', 'ext', 'size'])
    for r in keep:
        w.writerow([r['id'], r['name'], r['path'], r['ext'], r['size']])
print('清单 ->', out)
