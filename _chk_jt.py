# -*- coding: utf-8 -*-
"""§155 落库后核对 + 台账重做"""
import sys, os, json, csv, re
sys.path.insert(0, r'E:\jin\netclass')
import app, db

COL = ['stem', 'options', 'answer', 'analysis', 'images', 'qtype', 'points',
       'pickable', 'txt_bad', 'txt_reason', 'has_answer', 'difficulty']

with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        n = c.execute('select count(*) from _qjt_bak').fetchone()[0]
        print('备份 _qjt_bak 行数', n)
        print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])

        # 逐列 diff
        bak = c.execute('select * from _qjt_bak').fetchall()
        cols = [d[0] for d in c.execute('select * from _qjt_bak limit 0').description]
        diff = {k: 0 for k in COL}
        changed_ids = set()
        for b in bak:
            bid = b[cols.index('id')]
            r = c.execute('select * from questions where id=?', (bid,)).fetchone()
            if not r:
                continue
            for k in COL:
                if k not in cols:
                    continue
                if (b[cols.index(k)] or '') != (r[cols.index(k)] or ''):
                    diff[k] += 1
                    changed_ids.add(bid)
        print('\n== diff（备份 vs 现表）==')
        for k, v in diff.items():
            if v:
                print('  %-12s %d' % (k, v))
        print('  受影响题数', len(changed_ids), '/ 备份', n)

        print('\n== 三题现况 ==')
        for qid in (2168652, 2140743, 1849690):
            r = c.execute('select id,seq,qtype,stem,options,answer,analysis,images,pickable,txt_reason from questions where id=?', (qid,)).fetchone()
            print('\n#%d seq=%d %s pick=%d' % (r[0], r[1], r[2], r[8]))
            print('  stem:', (r[3] or '').replace('\n', ' ⏎ ')[:260])
            print('  opts:', (r[4] or '')[:260])
            print('  ans :', (r[5] or '')[:80])
            print('  anl :', (r[6] or '').replace('\n', ' ⏎ ')[:200])
            print('  imgs:', (r[7] or '')[:80])
            print('  reason:', r[9] or '')

        # 抽样 6 条批量剥块的现况
        print('\n== 批量剥块抽样 ==')
        ids = c.execute("select id from _qjt_bak where id not in (1849690,2168652,2140743) limit 8").fetchall()
        for (qid,) in ids:
            r = c.execute('select id,substr(stem,1,180),pickable from questions where id=?', (qid,)).fetchone()
            print(' #%d pick=%d  %s' % (r[0], r[2], (r[1] or '').replace('\n', ' ⏎ ')[:170]))

        # ---------- 台账重做 ----------
        fn = r'E:\jin\netclass\data\export\解题思路混入题干_处置_20261214.csv'
        rows = []
        for b in bak:
            bid = b[cols.index('id')]
            r = c.execute('select id,resource_id,seq,stem,pickable,txt_reason from questions where id=?', (bid,)).fetchone()
            if not r:
                continue
            act = u'出池' if r[4] == 0 else u'剥掉方法块'
            bstem = b[cols.index('stem')] or ''
            rows.append([r[0], r[1], r[2], act, r[5] or '',
                         bstem,
                         r[3] if r[4] == 1 else bstem])
        with open(fn, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow([u'题号', u'卷ID', u'题序', u'处置', u'说明', u'修复前题干', u'修复后题干'])
            w.writerows(rows)
        print('\n台账 %d 行 → %s' % (len(rows), fn))
