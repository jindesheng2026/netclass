# -*- coding: utf-8 -*-
"""安全回填 questions.pickable（2026-12-29 组卷闸门收口）。

与旧 tools/build_pickable.py 的区别：
  · 口径 = pick_rules.cond（SQL，已修 multi/选项图误杀/占位答案/结构规则）
           + pool_gate.content_problems（答案纯图、页码页脚、分卷标记等 Python 规则）
           + 资源级 internal_only/教辅/dup_of + active sev>=1 旗标；
  · 默认只读 dry-run，打印「会出池 / 会回池」数量与两类样例；
  · --apply 默认只做「收窄」（把不合格的 1 改成 0），不自动把历史上人工/批次压下去的
    0 重新放开；确需回池加 --allow-reenable，且先备份；
  · --copy-to PATH 先复制一份库到 PATH 再操作，绝不直接动原库；
  · 直接对 data/app.db 执行 --apply 时自动用 SQLite backup 生成
    data/backup/app_before_pickable_<时间>.db，再写库。

推荐用法（先副本验证，不碰生产库）：
  python tools/rebuild_pickable.py --copy-to data/app_pickable_test.db
  # 检查 dry-run 输出后再对副本 apply：
  python tools/rebuild_pickable.py --db data/app_pickable_test.db --apply
  # 确认副本无误、已手工备份后，再执行生产（脚本会自动再备份一次）：
  python tools/rebuild_pickable.py --apply
  # 生产写库前/后还需让 issue_registry 登记 Q37–Q43（质检 worker 的 qa.py 负责；
  # 本脚本不修改 issue_registry，只提示命令）：
  python qa.py --seed
"""
import argparse
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import pick_rules  # noqa: E402
import pool_gate   # noqa: E402

DEFAULT_DB = os.path.join(ROOT, 'data', 'app.db')
BACKUP_DIR = os.path.join(ROOT, 'data', 'backup')


def _copy_db(src, dst):
    """用 sqlite backup API 复制，保证一致性（不直接复制可能正在写的文件）。"""
    os.makedirs(os.path.dirname(os.path.abspath(dst)) or '.', exist_ok=True)
    s = sqlite3.connect(src)
    d = sqlite3.connect(dst)
    try:
        s.backup(d)
    finally:
        d.close()
        s.close()


def _backup_db(conn):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    dst = os.path.join(BACKUP_DIR, 'app_before_pickable_%s.db' % time.strftime('%Y%m%d_%H%M%S'))
    d = sqlite3.connect(dst)
    try:
        conn.backup(d)
    finally:
        d.close()
    return dst


def scan(conn, batch=5000, max_id=None):
    """只读扫描，返回 (to_zero, to_one, samples, total)。"""
    conn.row_factory = sqlite3.Row
    cond = pick_rules.cond('q', 'r.subject')
    qmax = max_id or conn.execute('SELECT MAX(id) FROM questions').fetchone()[0] or 0
    to_zero, to_one = [], []
    samples = {'zero': [], 'one': []}
    lo = 1
    total = 0
    while lo <= qmax:
        hi = lo + batch - 1
        sql = (
            'SELECT q.id, q.pickable, q.qtype, q.stem, q.options, q.answer, q.has_answer, '
            'r.internal_only AS internal_only, r.dup_of AS dup_of, r.category AS category, '
            'EXISTS(SELECT 1 FROM quality_flags qf WHERE qf.qid=q.id AND qf.active=1 '
            'AND COALESCE(qf.sev,0)>=1) AS flagged, '
            'CASE WHEN (%s) THEN 1 ELSE 0 END AS sql_ok '
            'FROM questions q JOIN resources r ON r.id=q.resource_id '
            'WHERE q.id>=? AND q.id<=?' % cond)
        for r in conn.execute(sql, (lo, hi)):
            total += 1
            d = dict(r)
            reasons = []
            if not d['sql_ok']:
                reasons.append('pick_rules.cond')
            if d.get('flagged'):
                reasons.append('active_flag')
            if d.get('internal_only'):
                reasons.append('internal_only')
            if (d.get('category') or '') == '教辅':
                reasons.append('教辅')
            if (d.get('dup_of') or '') not in ('', None) and str(d.get('dup_of')) != '0':
                reasons.append('dup_of')
            probs = pool_gate.content_problems(d)
            if probs:
                reasons.extend(probs)
            desired = 0 if reasons else 1
            cur = int(d.get('pickable') or 0)
            if cur == 1 and desired == 0:
                to_zero.append((d['id'], reasons))
                if len(samples['zero']) < 20:
                    samples['zero'].append((d['id'], (d.get('stem') or '')[:50], '；'.join(reasons)[:80]))
            elif cur == 0 and desired == 1:
                to_one.append((d['id'],))
                if len(samples['one']) < 20:
                    samples['one'].append((d['id'], (d.get('stem') or '')[:50]))
        lo = hi + 1
    return to_zero, to_one, samples, total


def apply_plan(conn, to_zero, to_one, allow_reenable=False, batch=500):
    ids0 = [x[0] for x in to_zero]
    ids1 = [x[0] for x in to_one] if allow_reenable else []
    t0 = time.time()
    for i in range(0, len(ids0), batch):
        ch = ids0[i:i + batch]
        conn.executemany('UPDATE questions SET pickable=0 WHERE id=?', [(x,) for x in ch])
        conn.commit()
    for i in range(0, len(ids1), batch):
        ch = ids1[i:i + batch]
        conn.executemany('UPDATE questions SET pickable=1 WHERE id=?', [(x,) for x in ch])
        conn.commit()
    return len(ids0), len(ids1), round(time.time() - t0, 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--db', default=DEFAULT_DB, help='目标数据库（默认 %s）' % DEFAULT_DB)
    ap.add_argument('--copy-to', default='', help='先复制数据库到该路径再扫描（副本验证用）')
    ap.add_argument('--apply', action='store_true', help='写库（默认只 dry-run）')
    ap.add_argument('--allow-reenable', action='store_true',
                    help='允许把历史上 pickable=0 的题按新口径回池（默认只收窄）')
    a = ap.parse_args(argv)
    db_path = a.db
    if a.copy_to:
        if os.path.abspath(a.copy_to) == os.path.abspath(a.db):
            raise SystemExit('--copy-to 不能和 --db 相同')
        print('复制数据库到副本：%s -> %s' % (a.db, a.copy_to), flush=True)
        _copy_db(a.db, a.copy_to)
        db_path = a.copy_to
    conn = sqlite3.connect(db_path, timeout=120)
    conn.execute('PRAGMA busy_timeout=120000')
    try:
        to_zero, to_one, samples, total = scan(conn)
        print('扫描 %d 题：会出池(pickable 1->0) %d，会回池(0->1) %d（默认不回池）'
              % (total, len(to_zero), len(to_one)))
        print('出池样例：')
        for x in samples['zero'][:10]:
            print('  #%s %s | %s' % (x[0], x[1], x[2]))
        print('回池样例（仅参考，--apply 不加 --allow-reenable 不执行）：')
        for x in samples['one'][:10]:
            print('  #%s %s' % (x[0], x[1]))
        if not a.apply:
            print('dry-run 完成，未写库。确认后：--apply（建议先在 --copy-to 副本上验证）')
            print('提示：生产执行前/后另需 `python qa.py --seed` 把 Q37–Q43 登记进 issue_registry'
                  '（先备份；本脚本不改 issue_registry）。')
            return 0
        is_prod = os.path.abspath(db_path) == os.path.abspath(DEFAULT_DB)
        if is_prod:
            b = _backup_db(conn)
            print('已备份原库：%s' % b, flush=True)
        n0, n1, sec = apply_plan(conn, to_zero, to_one, allow_reenable=a.allow_reenable)
        print('已写库：出池 %d，回池 %d，用时 %.1fs（库：%s）' % (n0, n1, sec, db_path))
        print('下一步：`python qa.py --seed` 登记 Q37–Q43 到 issue_registry（先备份；本脚本未执行）。')
        return 0
    finally:
        conn.close()


if __name__ == '__main__':
    sys.exit(main())
