# -*- coding: utf-8 -*-
"""初中数学补题收尾：等主任务打印汇总 -> 同步 resources 计数 -> 导出与原卷比对异常清单
用法: python tools\cm3_after.py
"""
import io, os, re, sqlite3, sys, time, csv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
LOG = os.path.join(ROOT, 'data', 'export', 'cm3p_all_apply.log')
OUT = os.path.join(ROOT, 'data', 'export')
MARK = u'汇总：'


def log(msg):
    line = u'[%s] %s' % (time.strftime('%H:%M:%S'), msg)
    print(line, flush=True)


def wait_done(timeout_min=120):
    t0 = time.time()
    while (time.time() - t0) < timeout_min * 60:
        try:
            with io.open(LOG, 'r', encoding='utf-8', errors='replace') as f:
                txt = f.read()
            if MARK in txt:
                return True
        except Exception:
            pass
        time.sleep(30)
    return False


def sync_counts():
    conn = sqlite3.connect(DB)
    conn.execute('PRAGMA busy_timeout=60000')
    rows = conn.execute("""
        SELECT r.id, r.question_count, r.answer_count,
               (SELECT COUNT(*) FROM questions q WHERE q.resource_id=r.id),
               (SELECT COUNT(*) FROM questions q WHERE q.resource_id=r.id AND q.has_answer=1)
        FROM resources r WHERE r.subject='数学'
    """).fetchall()
    diff = [r for r in rows if (r[1] or 0) != r[3] or (r[2] or 0) != r[4]]
    log(u'数学资源 %d 份，计数不一致 %d 份' % (len(rows), len(diff)))
    bak = os.path.join(OUT, 'cm3_counts_bak_%s.csv' % time.strftime('%Y%m%d_%H%M'))
    with io.open(bak, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['resource_id', 'old_q', 'old_a', 'new_q', 'new_a'])
        for r in diff:
            w.writerow([r[0], r[1], r[2], r[3], r[4]])
    log(u'备份: %s' % bak)
    conn.executemany('UPDATE resources SET question_count=?, answer_count=? WHERE id=?',
                     [(r[3], r[4], r[0]) for r in diff])
    conn.commit()
    conn.close()
    log(u'计数已同步 %d 份' % len(diff))


def export_orig_problems():
    pat = re.compile(u'\\[orig\\] 卷(\\d+) (few_bad|fail)（(\\d+)/(\\d+) 题对不上）')
    bad, few = [], []
    with io.open(LOG, 'r', encoding='utf-8', errors='replace') as f:
        for line in f:
            m = pat.search(line)
            if not m:
                continue
            rid, kind, a, b = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
            (bad if kind == 'fail' else few).append((rid, kind, a, b, round(100.0 * a / max(b, 1), 1)))
    p = os.path.join(OUT, 'cm3_原卷比对异常_%s.csv' % time.strftime('%Y%m%d'))
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['resource_id', '级别', '对不上题数', '原卷题数', '失配率%'])
        for row in sorted(bad, key=lambda x: -x[4]) + sorted(few, key=lambda x: -x[4]):
            w.writerow(row)
    log(u'原卷比对：fail %d 卷、few_bad %d 卷 -> %s' % (len(bad), len(few), p))
    return p


if __name__ == '__main__':
    log(u'等待主任务结束（最多 120 分钟）…')
    ok = wait_done()
    log(u'检测到汇总标记: %s' % ok)
    time.sleep(5)
    sync_counts()
    export_orig_problems()
    log(u'收尾完成')