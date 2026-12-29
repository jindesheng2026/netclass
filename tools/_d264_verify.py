# -*- coding: utf-8 -*-
"""D264 入库后校验：题数、pickable、图片文件、备份完整性"""
import sys, os, json, glob, sqlite3
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
MED = os.path.join(ROOT, 'data', 'media')
bak = sorted(glob.glob(os.path.join(ROOT, 'data', 'backup', 'D264_入库_*.json')))[-1]
print('备份 %s' % os.path.basename(bak))
b = json.load(open(bak, encoding='utf-8'))
new = b['new']
ans = b['answer_filled']
print('新增记录 %d 条，补答案 %d 条' % (len(new), len(ans)))

con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
total = con.execute('SELECT COUNT(*) c FROM questions').fetchone()['c']
print('全库题数 %d' % total)

print('\n--- 新增题落地情况 ---')
missing, nopic, ok = 0, 0, 0
for x in new:
    q = con.execute('SELECT id,resource_id,seq,stem,images,pickable,has_answer,analysis FROM questions WHERE id=?',
                    (x['qid'],)).fetchone()
    if not q:
        missing += 1
        print('  缺失 qid=%s' % x['qid'])
        continue
    imgs = json.loads(q['images'] or '[]')
    miss_img = [f for f in imgs if not os.path.exists(os.path.join(MED, str(q['resource_id']), f))]
    if miss_img:
        nopic += 1
        print('  缺图 qid=%s rid=%s %s' % (q['id'], q['resource_id'], miss_img))
    ok += 1
print('落地 %d / 缺失 %d / 缺图 %d' % (ok, missing, nopic))

print('\n--- 各卷计数 ---')
per = {}
for x in new:
    per.setdefault(x['rid'], []).append(x['qid'])
for rid, ids in per.items():
    r = con.execute('SELECT name,question_count,answer_count FROM resources WHERE id=?', (rid,)).fetchone()
    real = con.execute('SELECT COUNT(*) c, SUM(has_answer) a, SUM(pickable) p FROM questions WHERE resource_id=?',
                       (rid,)).fetchone()
    print('%-6s 记录+%-3d 资源计%-3d 实际%-3d 有答案%-3d 可抽%-3d  %s'
          % (rid, len(ids), r['question_count'], real['c'], real['a'] or 0, real['p'] or 0, (r['name'] or '')[:30]))

print('\n--- 抽查新增题 ---')
for x in new[:5]:
    q = con.execute('SELECT id,resource_id,seq,src_seq,stem,answer,images FROM questions WHERE id=?',
                    (x['qid'],)).fetchone()
    print('  qid%-8s rid%-6s seq%-3s 卷面%-4s %s' % (q['id'], q['resource_id'], q['seq'], q['src_seq'],
                                                 (q['stem'] or '')[:46].replace('\n', ' ')))
    print('          答案:%s  图:%s' % ((q['answer'] or '')[:16], q['images']))

print('\n--- 补答案抽查 ---')
for x in ans[:5]:
    q = con.execute('SELECT id,resource_id,answer,has_answer FROM questions WHERE id=?', (x['qid'],)).fetchone()
    print('  qid%-8s rid%-6s 原:%s → 现:%s has=%s' % (q['id'], q['resource_id'], (x['old'] or '')[:10],
                                                 (q['answer'] or '')[:12], q['has_answer']))

print('\n--- 卷级台账 ---')
fl = con.execute("SELECT flag,COUNT(*) c FROM quality_flags WHERE source='d264' GROUP BY flag").fetchall()
for f in fl:
    print('  %-22s %d' % (f['flag'], f['c']))
