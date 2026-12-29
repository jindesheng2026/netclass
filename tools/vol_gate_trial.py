# -*- coding: utf-8 -*-
r"""vol_gate 分级启用：只读影响面评估 + 开关 + 小批试跑。

    python tools\vol_gate_trial.py --report    只读：会被拦的卷、抽样、D 级在池题分层
    python tools\vol_gate_trial.py --enable    写 settings.vol_gate=1（可 --disable 回退）
    python tools\vol_gate_trial.py --trial 6   小批试跑：对候选卷调用 ingest.parse_one 观察准入

设计原则：分级启用只拦「自动解析」，人工 force 仍可放行；
不改 questions / volume_health / issue_registry，只动 settings 一个开关。
"""
import argparse
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
import db as _db
_db.DB = _db.DB if hasattr(_db, 'DB') else None


def conn():
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA busy_timeout=120000')
    return c


def pending(c):
    """待自动解析的卷（parse_one 不会跳过的那些），带卷级分级。"""
    return c.execute("""SELECT r.id, r.name, r.ext, r.parse_status, v.grade, v.score,
                               v.n_pool, v.ans_rate, v.reason
                        FROM resources r JOIN volume_health v ON v.rid=r.id
                        WHERE (r.parse_status IS NULL OR r.parse_status NOT IN ('parsed','noanswer','review'))
                          AND r.ext IN ('.doc','.docx','.pdf')
                        ORDER BY v.score, r.id""").fetchall()


def report():
    c = conn()
    rows = pending(c)
    from collections import Counter
    print('待自动解析卷 %d，分级分布 %s' % (len(rows), dict(Counter(r['grade'] for r in rows))))
    blocked = [r for r in rows if r['grade'] == 'D']
    print('vol_gate=1 时会拦下 D 级卷 %d（占 %.1f%%），人工 force 可放行'
          % (len(blocked), 100.0 * len(blocked) / (len(rows) or 1)))
    print('\n=== 会被拦的 D 级卷样例（分数最低 8 个）===')
    for r in blocked[:8]:
        print('  rid=%-8s %-3s %3d分 在池%-4s 答案率%.2f  %s'
              % (r['id'], r['grade'], r['score'], r['n_pool'], r['ans_rate'] or 0,
                 (r['name'] or '')[:44]))
    print('\n=== 放行的高等级卷样例（A 级 5 个）===')
    for r in [x for x in rows if x['grade'] == 'A'][:5]:
        print('  rid=%-8s %-3s %3d分 在池%-4s  %s'
              % (r['id'], r['grade'], r['score'], r['n_pool'], (r['name'] or '')[:44]))

    # D 级在池题分层：低分原因
    d = c.execute("""SELECT ans_conf, anl, kp, img, vol_grade, score, COUNT(*) n
                     FROM question_quality WHERE score<60
                     GROUP BY 1,2,3,4,5,6 ORDER BY n DESC""").fetchall()
    tot = sum(r['n'] for r in d)
    lack = sum(r['n'] for r in d if r['anl'] == 0 and r['kp'] == 0 and r['ans_conf'] == 40)
    print('\n=== D 级在池题 %d，低分原因分层 ===' % tot)
    print('  「答案正常但缺解析+缺kp」：%d（%.1f%%）→ 属内容缺失，补内容即可回 A 级'
          % (lack, 100.0 * lack / (tot or 1)))
    print('  「答案被 Q34 标为少数派」：%d → 待裁决，裁决后重算分'
          % sum(r['n'] for r in d if r['ans_conf'] == 20))
    print('  其余（含图/D级卷等）：%d → 降权观察，不出池' % (tot - lack - sum(r['n'] for r in d if r['ans_conf'] == 20)))
    for r in d[:6]:
        print('    ans_conf=%d anl=%d kp=%d img=%d vol=%s score=%d : %d 题'
              % (r['ans_conf'], r['anl'], r['kp'], r['img'], r['vol_grade'], r['score'], r['n']))
    print('\n结论：D 级题绝大多数是真题缺解析/知识点，不宜出池；'
          '处置顺序 = 补内容(P0-2) → 重算质量分 → 抽题降权(P1-4)。')
    c.close()
    return rows, blocked


def set_gate(v):
    _db.set_setting('vol_gate', str(v))
    print('settings.vol_gate =', _db.get_setting('vol_gate'))


def trial(n):
    import ingest
    c = conn()
    rows, blocked = report()
    # 优先试会被拦的 D 级卷（不写题，零风险），再试 2 个 A 级卷（正常解析）
    cand = [r for r in blocked[:max(1, n - 2)]] + [r for r in rows if r['grade'] == 'A'][:2]
    cand = cand[:n]
    print('\n=== 小批试跑 %d 卷（vol_gate=%s）===' % (len(cand), _db.get_setting('vol_gate', '0')))
    for r in cand:
        t0 = time.time()
        try:
            out = ingest.parse_one(r['id'], force=False)
            print('  rid=%-8s %s %3d分 → ok=%s status=%s count=%s  %.1fs  %s'
                  % (r['id'], r['grade'], r['score'], out.get('ok'), out.get('status', '-'),
                     out.get('count', '-'), time.time() - t0, (out.get('msg') or '')[:70]))
        except Exception as e:
            print('  rid=%-8s %s → 异常 %s' % (r['id'], r['grade'], e))
    c.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--enable', action='store_true')
    ap.add_argument('--disable', action='store_true')
    ap.add_argument('--trial', type=int, default=0)
    a = ap.parse_args()
    if a.enable:
        set_gate(1)
    if a.disable:
        set_gate(0)
    if a.report or not (a.enable or a.disable or a.trial):
        report()
    if a.trial:
        trial(a.trial)


if __name__ == '__main__':
    main()
