# -*- coding: utf-8 -*-
"""题干混答案段：分型落地。型2 尾部截断（备份可回滚），型1 标记出池，型3 只统计。"""
import sys, re, csv, time, collections
sys.path.insert(0, r'E:\jin\netclass')
import db

APPLY = len(sys.argv) > 1 and sys.argv[1] == 'apply'
A_MARK = re.compile(u'^【(考查知识点|分析|解答|详解|点睛|点评|答案|解析|思路点拨)】')
D_ANS = re.compile(u'^(解|证明|答|分析|点评|解析|思路分析)[：:]')
E_REF = re.compile(u'^(参考答案|答案与解析|答案详解|全解全析)')
F_LINE = re.compile(u'^\\s*\\d+\\s*[.．、]\\s*[A-DＡ-Ｄ]\\s*[，,、]?\\s*(解析|提示|详解)?')
C_STEP = re.compile(u'^(去括号得|移项得|合并同类项得|系数化为|原式\\s*=|两边同)')

def hit_line(lines):
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            continue
        for rx, name in ((A_MARK, 'A'), (E_REF, 'E'), (D_ANS, 'D'), (F_LINE, 'F'), (C_STEP, 'C')):
            if rx.search(s):
                return i, name
    return None, None

def clean(s):
    return ''.join(ch for ch in (s or '') if not (0xD800 <= ord(ch) <= 0xDFFF))

t0 = time.time()
rows = []
pk1 = collections.Counter()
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
            i, name = hit_line(lines)
            if name is None:
                continue
            k = sum(1 for x in lines[:i] if x.strip())
            n = sum(1 for x in lines if x.strip())
            if k == 0:
                t = '型1'
                pk1[q[3]] += 1
            elif k >= n - 1 and n >= 3:
                t = '型2'
                head = '\n'.join(lines[:i]).strip()
                rows.append([q[1], q[0], q[2], q[3], name, len(head), clean(head), clean(s)])
            else:
                t = '型3'
print('型1 出池分布', pk1.most_common(), '合计', sum(pk1.values()))
print('型2 可选截断', len(rows), '%.0fs' % (time.time() - t0))
ok = [r for r in rows if r[5] >= 15]
print('型2 截断后留存≥15字', len(ok))
p = r'E:\jin\netclass\data\export\题干尾部答案段_截断清单_20261213.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['rid', 'qid', 'seq', 'pickable', '判据', '留存字数', '截断后题干', '旧题干'])
    w.writerows(ok)
print('->', p)
import random
random.seed(31)
for r in random.sample(ok, min(14, len(ok))):
    print('\nrid=%s seq=%s pk=%s %s 留%d字' % (r[0], r[2], r[3], r[4], r[5]))
    print('  新:', r[6].replace('\n', ' / ')[:150])

if APPLY:
    import datetime
    ts = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    with db.db() as c:
        c.execute('CREATE TABLE IF NOT EXISTS _ansmix_bak(qid INTEGER, rid INTEGER, stem TEXT, ts TEXT)')
        c.execute('DELETE FROM _ansmix_bak')
        for r in ok:
            c.execute('insert into _ansmix_bak(qid,rid,stem,ts) values(?,?,?,?)', (r[1], r[0], r[7].split('\u0000')[0], ts))
        c.commit()
        n = 0
        for r in ok:
            cur = c.execute('update questions set stem=? where id=?', (r[6], r[1]))
            n += cur.rowcount
            if n % 500 == 0:
                c.commit()
        c.commit()
        bad = sum(1 for r in ok if (c.execute('select stem from questions where id=?', (r[1],)).fetchone()[0] or '').strip() != r[6].strip())
        print('备份', c.execute('select count(*) from _ansmix_bak').fetchone()[0], '更新', n, '不一致', bad,
              'pickable', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
