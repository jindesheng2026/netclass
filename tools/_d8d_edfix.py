import sqlite3, sys, json, io, re, time
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
APPLY = '--apply' in sys.argv
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
cat = json.load(io.open(r'E:\jin\netclass\data\unit_catalog.json', encoding='utf-8'))
STD = set(k.split('|')[1] for k in cat if k.count('|') >= 3)

MAP = [('沪科54', '沪科版（五四制）'), ('沪科', '沪科版'), ('沪教54', '沪教版（五四制）'), ('沪教', '沪教版'),
       ('鲁教54', '鲁教版（五四制）'), ('鲁教', '鲁教版（五四制）'), ('人教', '人教版'), ('北师', '北师大版'),
       ('华师', '华东师大版'), ('冀教', '冀教版'), ('北京', '北京版'), ('苏科', '苏科版'), ('青岛', '青岛版'),
       ('浙教', '浙教版'), ('湘教', '湘教版'), ('外研', '外研版'), ('苏教', '苏教版'), ('粤教', '粤教版')]
def by_name(nm):
    for k, v in MAP:
        if nm.startswith('【%s' % k) or ('【%s】' % k) in nm:
            return v
    for k, v in (('北师大版', '北师大版'), ('华东师大版', '华东师大版'), ('华师大版', '华东师大版'),
                 ('人教版', '人教版'), ('沪教版（五四制）', '沪教版（五四制）'), ('鲁教版（五四制）', '鲁教版（五四制）')):
        if k in nm:
            return v
    for k, v in MAP:
        if '【%s' % k in nm:
            return v
    return None

IDS = list(range(738871, 738918))
fix, bad = [], []
for rid in IDS:
    r = c.execute('SELECT name, edition FROM resources WHERE id=?', (rid,)).fetchone()
    if not r: continue
    nm, old = r['name'], (r['edition'] or '').strip()
    want = by_name(nm)
    if want and want != old:
        fix.append((rid, nm, old, want))
    elif not want:
        bad.append((rid, nm, old))
print('待修 %d 卷（标准版本共 %d 种）' % (len(fix), len(STD)))
for x in fix: print('  %d %-40s %-8s -> %s' % (x[0], x[1][:40], x[2] or '(空)', x[3]))
if bad:
    print('--- 无法从卷名判定，未动 ---')
    for x in bad: print('  %d %-40s %s' % (x[0], x[1][:40], x[2] or '(空)'))
if APPLY and fix:
    bk = r'E:\jin\netclass\data\backup\D8D_版本归_%s.json' % time.strftime('%Y%m%d_%H%M%S')
    json.dump([{'id': x[0], 'old': x[2], 'new': x[3]} for x in fix], io.open(bk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in fix:
        c.execute('UPDATE resources SET edition=? WHERE id=?', (x[3], x[0]))
    c.commit()
    print('已写库，备份:', bk)
print('--- 全库同类扫描（七年级数学试卷，edition 不在教材目录键内）---')
rows = c.execute("""SELECT edition, COUNT(*) n FROM resources
                    WHERE subject='数学' AND grade='七年级' AND is_exam=1 GROUP BY 1""").fetchall()
out = [(e or '(空)', n) for e, n in ((r['edition'], r['n']) for r in rows) if (e or '') not in STD]
for e, n in sorted(out, key=lambda x: -x[1]): print('  %-12s %d 卷' % (e, n))
print('非标准合计: %d 卷' % sum(n for _, n in out))
