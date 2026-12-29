# -*- coding: utf-8 -*-
"""题干粘连答案段：只认「思路分析/名师详解/考点/分析/解答/点评/详解/解析」这类
明确答案段标记，在标记处截断，保留前面的题面。不含「解：」「答：」（这两个常是题面本身）。"""
import sys, re, csv, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
S_STRONG = re.compile(u'^【?(思路分析|名师详解|名师点睛|考点|分析|解答|点评|详解|解析|思路点拨)】?[：:]?')
def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

rows = []
pk = collections.Counter()
kind = collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur = c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b = cur.fetchmany(2000)
        if not b:
            break
        for q in b:
            s = q[4] or ''
            lines = s.split('\n')
            idx = -1
            for i, ln in enumerate(lines):
                t = ln.strip()
                if t and S_STRONG.match(t) and len(t) <= 40:
                    idx = i
                    break
            if idx <= 0:
                continue
            head = '\n'.join(lines[:idx]).strip()
            if len(head) < 12:
                continue
            if S_STRONG.search(head.split('\n')[0]) and len(head) <= 12:
                continue
            pk[q[3]] += 1
            kind[S_STRONG.match(lines[idx].strip()).group(1)] += 1
            rows.append([q[1], q[0], q[2], q[3], clean(head), clean(s)])

print('可截断', len(rows), 'pool', pk.most_common())
print('标记', kind.most_common())
p = r'E:\jin\netclass\data\export\题干粘连答案段_截断清单_20261213.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', 'pickable', '截断后题干', '旧题干'])
    w.writerows(rows)
print('->', p)
random.seed(51)
for r in random.sample(rows, min(12, len(rows))):
    print('\nrid=%s seq=%s pk=%s' % (r[0], r[2], r[3]))
    print('  新:', r[4].replace('\n', ' / ')[:170])

if APPLY:
    import datetime
    BAK = '_ansmix_bak2' if '(2)' in sys.argv else '_ansmix_bak'
    ts = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    with db.db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)' % BAK)
        c.execute('DELETE FROM %s' % BAK)
        for r in rows:
            c.execute('insert into %s(qid,rid,stem,ts) values(?,?,?,?)' % BAK, (r[1], r[0], r[5], ts))
        c.commit()
        n = 0
        for r in rows:
            cur = c.execute('update questions set stem=? where id=?', (r[4], r[1]))
            n += cur.rowcount
            if n % 500 == 0:
                c.commit()
        c.commit()
        bad = sum(1 for r in rows if (c.execute('select stem from questions where id=?', (r[1],)).fetchone()[0] or '').strip() != r[4].strip())
        print('备份', c.execute('select count(*) from %s' % BAK).fetchone()[0], '更新', n, '不一致', bad,
              'pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
