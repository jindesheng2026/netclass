# -*- coding: utf-8 -*-
"""按跨卷解析雷同率给全库分档，并可选清空 C 档解析。

用法：
  python tools/tier_copyright.py            # 只统计，输出清单 CSV
  python tools/tier_copyright.py --clear    # 备份后清空 C 档 analysis
"""
import os
import re
import sys
import csv
import sqlite3
import hashlib
from datetime import datetime

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')
OUT_DIR = os.path.dirname(DB)
CJK = re.compile(r'[\u4e00-\u9fa5]')


def norm(s):
    return re.sub(r'\s+', '', (s or '')).strip()


def h(s):
    return hashlib.md5(s.encode('utf-8', 'ignore')).hexdigest()


def main():
    clear = '--clear' in sys.argv
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    # 1) 建/复用标记表
    db.execute('''CREATE TABLE IF NOT EXISTS copyright_tier(
        resource_id INTEGER PRIMARY KEY, tier TEXT, dup_rate REAL,
        ana_total INTEGER, ana_dup INTEGER, cleared_at TEXT, note TEXT)''')
    db.commit()

    # 2) 收集解析
    rows = db.execute("""SELECT id, resource_id, analysis FROM questions
        WHERE COALESCE(analysis,'')<>'' AND length(analysis)>=20""").fetchall()
    print('有效解析题：%d' % len(rows))

    hash_rids = {}
    q_of_rid = {}
    for r in rows:
        a = r['analysis']
        if not CJK.search(a):
            continue                      # 纯答案串，不算雷同
        k = h(norm(a))
        hash_rids.setdefault(k, {})
        hash_rids[k][r['resource_id']] = hash_rids[k].get(r['resource_id'], 0) + 1
        q_of_rid[r['resource_id']] = q_of_rid.get(r['resource_id'], 0) + 1

    # 3) 卷级雷同题数（解析出现在 >=2 份卷）
    dup_of_rid = {}
    for k, d in hash_rids.items():
        if len(d) >= 2:
            for rid, c in d.items():
                dup_of_rid[rid] = dup_of_rid.get(rid, 0) + c

    subj = {r['id']: (r['subject'] or '') for r in db.execute('SELECT id,subject FROM resources')}
    name = {r['id']: (r['name'] or '') for r in db.execute('SELECT id,name FROM resources')}

    # 4) 分档：题量>=8 才有统计意义
    tiers = []
    for rid, tot in q_of_rid.items():
        if tot < 8:
            continue
        d = dup_of_rid.get(rid, 0)
        rate = d / tot
        tier = 'C' if rate > 0.6 else ('B' if rate >= 0.2 else 'A')
        tiers.append((rid, tier, round(rate * 100, 1), tot, d))
    tiers.sort(key=lambda x: -x[2])

    cnt = {'A': 0, 'B': 0, 'C': 0}
    qcnt = {'A': 0, 'B': 0, 'C': 0}
    for rid, t, rate, tot, d in tiers:
        cnt[t] += 1
        qcnt[t] += tot
    print('\n===== 三档分档（题量≥8 的卷）=====')
    for t in ('C', 'B', 'A'):
        print('  %s 档：%5d 卷，%6d 道有解析题' % (t, cnt[t], qcnt[t]))
    small = len(q_of_rid) - len(tiers)
    print('  题量<8 的卷：%d 卷（不参与分档，解析保留）' % small)

    # 5) 写清单
    p_list = os.path.join(OUT_DIR, '版权分档_清单.csv')
    with open(p_list, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['resource_id', '档位', '跨卷雷同率%', '有解析题数', '与他卷雷同题数', '科目', '卷名'])
        for rid, t, rate, tot, d in tiers:
            w.writerow([rid, t, rate, tot, d, subj.get(rid, ''), name.get(rid, '')])
    print('\n清单已写：%s' % p_list)

    for t in ('C', 'B'):
        ex = [x for x in tiers if x[1] == t][:8]
        print('\n----- %s 档示例 -----' % t)
        for rid, _, rate, tot, d in ex:
            print('  %6d %5.1f%% %3d/%3d %s' % (rid, rate, d, tot, name.get(rid, '')[:40]))

    # 6) 落标记表
    db.executemany('''INSERT INTO copyright_tier(resource_id,tier,dup_rate,ana_total,ana_dup)
        VALUES(?,?,?,?,?)
        ON CONFLICT(resource_id) DO UPDATE SET tier=excluded.tier,
        dup_rate=excluded.dup_rate, ana_total=excluded.ana_total, ana_dup=excluded.ana_dup''',
        [(rid, t, rate, tot, d) for rid, t, rate, tot, d in tiers])
    db.commit()

    if not clear:
        print('\n[干跑] 未清空。加 --clear 执行 C 档解析清空。')
        db.close()
        return

    # 7) 备份 + 清空 C 档
    c_rids = [rid for rid, t, *_ in tiers if t == 'C']
    if not c_rids:
        print('无 C 档，跳过。')
        db.close()
        return
    ph = ','.join('?' * len(c_rids))
    victim = db.execute('SELECT id,resource_id,analysis FROM questions WHERE resource_id IN (%s) '
                        'AND COALESCE(analysis,\'\')<>\'\'' % ph, c_rids).fetchall()
    bak = os.path.join(OUT_DIR, '_清空解析_C档_备份.csv')
    with open(bak, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'resource_id', 'analysis'])
        for r in victim:
            w.writerow([r['id'], r['resource_id'], r['analysis']])
    print('\n备份 %d 行 → %s' % (len(victim), bak))

    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cur = db.executemany('UPDATE questions SET analysis=\'\' WHERE id=?', [(r['id'],) for r in victim])
    db.commit()
    n = db.execute('SELECT COUNT(*) FROM questions WHERE resource_id IN (%s) AND COALESCE(analysis,\'\')<>\'\'' % ph,
                   c_rids).fetchone()[0]
    print('已清空 C 档 %d 卷的解析，剩余未清 %d 行' % (len(c_rids), n))
    db.executemany('UPDATE copyright_tier SET cleared_at=? WHERE resource_id=?', [(now, r) for r in c_rids])
    db.commit()
    db.close()


if __name__ == '__main__':
    main()
