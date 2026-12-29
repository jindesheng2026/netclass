# -*- coding: utf-8 -*-
"""dry：统计 images 数组里「数组有、但题干/选项/答案/解析都不引用」的脏元素。"""
import sys, re, json, sqlite3, os, csv
sys.path.insert(0, r'E:\jin\netclass')

IMG = re.compile(u'【IMG:([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

cur = conn.execute("select id,resource_id,stem,options,answer,analysis,images,pickable from questions")
tot = 0; with_img = 0; badjson = 0
junk_rows = 0; junk_elems = 0; rids = set()
dist = {}
samples = []
ON_DISK = {}

def exists(rid, name):
    k = (rid, name)
    if k not in ON_DISK:
        ON_DISK[k] = os.path.exists(os.path.join(r'E:\jin\netclass\data\media', str(rid), name))
    return ON_DISK[k]

while True:
    rows = cur.fetchmany(20000)
    if not rows:
        break
    for qid, rid, stem, opts, ans, ana, imgs, pk in rows:
        tot += 1
        if not imgs or imgs in ('[]', 'null', 'None', '{}'):
            continue
        with_img += 1
        try:
            arr = json.loads(imgs)
            if not isinstance(arr, list):
                badjson += 1
                continue
        except Exception:
            badjson += 1
            continue
        txt = (stem or '') + '\n' + (opts or '') + '\n' + (ans or '') + '\n' + (ana or '')
        refs = set(IMG.findall(txt))
        junk = [x for x in arr if x not in refs]
        if junk:
            junk_rows += 1
            junk_elems += len(junk)
            rids.add(rid)
            k = len(junk)
            dk = k if k <= 5 else ('6-10' if k <= 10 else '11-50' if k <= 50 else '51-200' if k <= 200 else '201+')
            dist[dk] = dist.get(dk, 0) + 1
            if len(samples) < 4000:
                samples.append((qid, rid, len(arr), len(refs), k, junk[:6], pk))
print('总行', tot, 'images非空', with_img, 'JSON异常', badjson)
print('有脏题数', junk_rows, '脏元素', junk_elems, '涉卷', len(rids))
print('每题脏数分布', sorted(dist.items(), key=lambda x: str(x[0])))

# 存盘供 apply 用
csvp = r'E:\jin\netclass\data\export\images脏数组_dry_20261212.csv'
with open(csvp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['qid', 'rid', '数组元素数', '引用数', '脏元素数', '脏元素样例6', '在池'])
    for s in samples:
        w.writerow([s[0], s[1], s[2], s[3], s[4], ' | '.join(s[5]), s[6]])
print('样例', len(samples), '->', csvp)
