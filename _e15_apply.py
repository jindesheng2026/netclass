# -*- coding: utf-8 -*-
"""D409 落库：只回写“原卷内联答案 == 沙盒值 且 库值与沙盒值内容真的不同（非写法差异）”的条目
- 判定顺序：写法归一化后相同 -> 不动（同一答案两种写法，库里是规范形态，更好）
- 原卷内联答案 == 库值 -> 不动
- 原卷内联答案 == 沙盒值 且 内容不同 -> 用原卷真值（=盒值）替换
- 其余（两边都不是 / 无内联答案）-> 不动，只记录待核
用法：python _e15_apply.py --truth data/export/答案错位真值_xxx.json --norm data/export/答案写法归一化_xxx.json [--dry]
"""
import os, sys, re, json, glob, time, argparse, sqlite3
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db as _db
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _e15_norm import canon, frac_eq

TAG = 'D409 原卷内联答案复核'


def same_val(a, b):
    ca, cb = canon(a), canon(b)
    return ca == cb or frac_eq(ca, cb) is True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--truth')
    ap.add_argument('--norm')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    tp = a.truth or sorted(glob.glob(r'data/export/答案错位真值_*.json'))[-1]
    np_ = a.norm or sorted(glob.glob(r'data/export/答案写法归一化_*.json'))[-1]
    t = json.load(open(tp, encoding='utf-8'))
    n = json.load(open(np_, encoding='utf-8'))
    same_keys = set()
    for i in n['still_diff']:
        pass
    # 写法相同的键：全部 - 仍不同
    truth_map = {}
    for v in t['vols']:
        for i in v['items']:
            truth_map[(v['rid'], i['seq'])] = i
    diff_keys = {(i['rid'], i['seq']) for i in n['still_diff']}

    plan = []
    for (rid, seq), i in truth_map.items():
        if (rid, seq) not in diff_keys:
            continue          # 写法差异，一并不动
        if i['verdict'] != '沙盒对':
            continue
        if same_val(i['lib'], i['truth'] or ''):
            continue          # 真值其实等于库值（写法不同而已）
        plan.append((rid, seq, i))
    print('可回写 %d 条（原卷真值=沙盒值，且库值与真值内容不同）' % len(plan))

    conn = sqlite3.connect(_db.DB_PATH)
    conn.execute('PRAGMA busy_timeout=900000')
    applied, skipped, ledger = 0, 0, []
    for rid, seq, i in plan:
        row = conn.execute('SELECT id,answer,has_answer FROM questions WHERE resource_id=? '
                           'AND (src_seq=? OR seq=?)', (rid, seq, seq)).fetchone()
        if not row:
            skipped += 1
            ledger.append({'rid': rid, 'seq': seq, 'act': 'notfound'})
            continue
        qid, cur, ha = row
        if not same_val(cur, i['lib']):
            skipped += 1
            ledger.append({'rid': rid, 'seq': seq, 'act': 'changed_elsewhere', 'now': (cur or '')[:40]})
            continue
        if not a.dry:
            bak = '_d409_%d_bak' % rid
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (bak,)).fetchone():
                conn.execute('CREATE TABLE "%s" AS SELECT id,seq,src_seq,answer,has_answer,txt_reason '
                             'FROM questions WHERE resource_id=?' % bak, (rid,))
            conn.execute('UPDATE questions SET answer=?, has_answer=?, txt_reason=? WHERE id=?',
                         ((i['truth'] or '').strip(), 1,
                          '%s：原值 %s → 原卷内联答案 %s' % (TAG, i['lib'][:40], (i['truth'] or '')[:40]), qid))
        applied += 1
        ledger.append({'rid': rid, 'qid': qid, 'seq': seq, 'qtype': i['qtype'],
                       'old': i['lib'], 'new': i['truth']})
    if not a.dry:
        conn.commit()
    conn.close()
    ts = time.strftime('%Y%m%d_%H%M')
    fp = os.path.join('data', 'export', '答案错位回写台账_%s.json' % ts)
    json.dump({'at': ts, 'truth': tp, 'norm': np_, 'applied': applied, 'skipped': skipped,
               'ledger': ledger}, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('回写 %d 条，跳过 %d 条；台账 %s%s' % (applied, skipped, fp, '（dry-run）' if a.dry else ''))
    for l in ledger[:10]:
        print(' %s #%s 旧=%s 新=%s' % (l['rid'], l['seq'], l.get('old', '')[:30], str(l.get('new'))[:30]))


if __name__ == '__main__':
    main()
