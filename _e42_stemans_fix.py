# -*- coding: utf-8 -*-
"""D435 题干尾部=答案：全库批量截断（判据在 qa.c_stem_has_ans）

用法：
  python _e42_stemans_fix.py            # 预演，只统计 + 出清单
  python _e42_stemans_fix.py --apply    # 建 _d435_bak 后写库；sev1 的写进 manual_block
"""
import argparse
import json
import os
import sqlite3

import qa

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA busy_timeout=900000')
    rows = con.execute("""SELECT id,resource_id,qtype,stem,answer,analysis,options,has_answer,pickable
                          FROM questions
                          WHERE COALESCE(answer,'')<>'' AND COALESCE(stem,'')<>''""").fetchall()
    fix, block, ask = [], [], []
    for r in rows:
        q = {'id': r['id'], 'qtype': r['qtype'], 'stem': r['stem'], 'answer': r['answer'],
             'analysis': r['analysis'] or '', 'options': r['options'] or []}
        res = qa.c_stem_has_ans(q, {})
        if not res:
            continue
        if isinstance(res, str):
            res = {'detail': res, 'sev': 1}
        full_new = (res.get('patch') or {}).get('stem')
        item = {'id': r['id'], 'rid': r['resource_id'], 'qtype': r['qtype'], 'pickable': r['pickable'],
                'detail': res['detail'], 'old': (r['stem'] or '')[-80:],
                'new': (full_new or '')[-80:], 'new_full': full_new, 'patch': res.get('patch') or {}}
        if res['sev'] == 0:
            fix.append(item)
        elif res['sev'] == 1:
            block.append(item)
        else:
            ask.append(item)
    print('命中 %d ｜可安全截断 %d（在池 %d）｜整题拦 %d（在池 %d）｜只标 %d（在池 %d）' % (
        len(fix) + len(block) + len(ask),
        len(fix), sum(1 for x in fix if x['pickable'] == 1),
        len(block), sum(1 for x in block if x['pickable'] == 1),
        len(ask), sum(1 for x in ask if x['pickable'] == 1)))
    for name, lst in (('截断', fix), ('拦截', block), ('只标', ask)):
        print('--- %s 前 8 条' % name)
        for x in lst[:8]:
            print('  #%d %s | old=…%s …new=…%s' % (x['id'], x['qtype'], x['old'][-40:], x['new'][-30:]))
    json.dump({'fix': fix, 'block': block, 'ask': ask},
              open(os.path.join(EXP, '_d435_plan.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    if not a.apply:
        print('预演结束，未写库')
        return

    ids = [x['id'] for x in fix + block]
    con.execute("DROP TABLE IF EXISTS _d435_bak")
    con.execute("CREATE TABLE _d435_bak (id INTEGER PRIMARY KEY, stem TEXT, answer TEXT, pickable INTEGER, has_answer INTEGER)")
    con.executemany("INSERT OR REPLACE INTO _d435_bak SELECT id,stem,answer,pickable,has_answer FROM questions WHERE id=?",
                    [(i,) for i in ids])
    for x in fix:
        p = x['patch']
        cols = ','.join('%s=?' % k for k in p)
        con.execute('UPDATE questions SET %s WHERE id=?' % cols, tuple(p.values()) + (x['id'],))
    n_blk = 0
    for x in block:
        con.execute("INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,datetime('now','localtime'))",
                    (x['id'], '题干尾部=答案且截不干净(D435/Q21)'))
        n_blk += 1
    con.commit()
    print('已写：改写 %d 条，manual_block +%d 条，备份表 _d435_bak %d 行' % (len(fix), n_blk, len(ids)))


main()
