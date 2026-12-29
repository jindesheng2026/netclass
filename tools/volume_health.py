# -*- coding: utf-8 -*-
r"""卷级质量体检：入库前的源头分级 + 0 在池卷原因归类 + 答案冲突清单。

只读为主：--report 打印汇总，--csv 导清单，--init 才建表并写卷级指标
（volume_health 是独立新表，不改 questions / resources / issue_registry）。

用法：
  python tools\volume_health.py --report
  python tools\volume_health.py --csv
  python tools\volume_health.py --init          建表 + 全量卷级指标（可重复跑）
  python tools\volume_health.py --rid 17501     单卷体检
"""
import argparse
import csv
import json
import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, 'data', 'app.db')
OUT = os.path.join(ROOT, 'data')


import qa  # noqa: E402  —— Q34 答案等价口径（norm_answer）只在 qa.py 定义一次


def conn():
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA busy_timeout=120000')
    return c


def ensure(c):
    c.execute("""CREATE TABLE IF NOT EXISTS volume_health(
        rid INTEGER PRIMARY KEY, n INTEGER, n_ans INTEGER, n_pool INTEGER,
        n_anl INTEGER, n_kp INTEGER, n_img INTEGER, n_imgmiss INTEGER,
        ans_rate REAL, pool_rate REAL, anl_rate REAL, kp_rate REAL,
        score INTEGER, grade TEXT, reason TEXT, checked_at TEXT)""")
    c.execute('CREATE INDEX IF NOT EXISTS ix_vh_score ON volume_health(score)')


def measure(c, rid=None):
    """一次聚合算全库（或单卷）卷级指标；不写库，返回 dict。"""
    where = 'WHERE q.resource_id=?' if rid else ''
    args = (rid,) if rid else ()
    sql = """SELECT q.resource_id rid,
                    COUNT(*) n,
                    SUM(CASE WHEN q.has_answer=1 THEN 1 ELSE 0 END) n_ans,
                    SUM(CASE WHEN q.has_answer=1 AND q.pickable=1 THEN 1 ELSE 0 END) n_pool,
                    SUM(CASE WHEN q.analysis IS NOT NULL AND q.analysis<>'' THEN 1 ELSE 0 END) n_anl,
                    SUM(CASE WHEN q.points IS NOT NULL AND q.points NOT IN ('','[]') THEN 1 ELSE 0 END) n_kp,
                    SUM(CASE WHEN q.has_answer=1 AND q.pickable=1 AND q.analysis IS NOT NULL AND q.analysis<>'' THEN 1 ELSE 0 END) n_pool_anl,
                    SUM(CASE WHEN q.has_answer=1 AND q.pickable=1 AND q.points IS NOT NULL AND q.points NOT IN ('','[]') THEN 1 ELSE 0 END) n_pool_kp,
                    SUM(CASE WHEN q.stem LIKE '%【IMG:%' THEN 1 ELSE 0 END) n_img
             FROM questions q """ + where + ' GROUP BY q.resource_id'
    out = {}
    for r in c.execute(sql, args):
        d = dict(r)
        n = d['n'] or 0
        d['ans_rate'] = round(1.0 * (d['n_ans'] or 0) / n, 3) if n else 0
        d['pool_rate'] = round(1.0 * (d['n_pool'] or 0) / n, 3) if n else 0
        d['anl_rate'] = round(1.0 * (d['n_anl'] or 0) / n, 3) if n else 0
        d['kp_rate'] = round(1.0 * (d['n_kp'] or 0) / n, 3) if n else 0
        out[d['rid']] = d
    # 图片缺失：只统计有 IMG 引用的卷，逐卷查文件太慢，用 quality_flags 的 img_missing 近似
    for r in c.execute("""SELECT rid, COUNT(*) c FROM quality_flags
                          WHERE flag='img_missing' AND active=1 GROUP BY rid"""):
        if r['rid'] in out:
            out[r['rid']]['n_imgmiss'] = r['c']
    return out


def score_of(d, res):
    """源头分级分数 0-100：答案抽取率 40 + 入池率 25 + 解析覆盖 20 + 知识点覆盖 15。"""
    s = 40 * d['ans_rate'] + 25 * d['pool_rate'] + 20 * d['anl_rate'] + 15 * d['kp_rate']
    return int(round(s))


def grade_of(s):
    if s >= 75:
        return 'A'
    if s >= 55:
        return 'B'
    if s >= 35:
        return 'C'
    return 'D'


def classify(c, metrics):
    """给 0 在池卷归原因，返回 {rid: reason} 与计数。"""
    rids = [r for r, d in metrics.items() if not d['n_pool']]
    info = {}
    for r in c.execute('SELECT id,name,parse_status,stage,is_answer_key,dup_of,internal_only,src_noans FROM resources'):
        if r['id'] in rids:
            info[r['id']] = dict(r)
    flags = {}
    for r in c.execute("""SELECT rid, COUNT(*) c FROM quality_flags
                          WHERE sev=1 GROUP BY rid"""):
        flags[r['rid']] = r['c']
    manual = set()
    for t in ('manual_block', 'pool_block'):
        try:
            for r in c.execute('SELECT DISTINCT q.resource_id r FROM %s b JOIN questions q ON q.id=b.qid' % t):
                manual.add(r['r'])
        except Exception:
            pass
    pending = {r['rid'] for r in c.execute("SELECT rid FROM ingest_pending WHERE status='wait'")}
    try:
        stages = (c.execute("SELECT value FROM settings WHERE key='pool_stages'").fetchone() or ['小学,初中'])[0]
    except Exception:
        stages = '小学,初中'
    stages = set((stages or '小学,初中').split(','))
    reason = {}
    for rid in rids:
        r = info.get(rid, {})
        ps = r.get('parse_status') or ''
        if r.get('is_answer_key'):
            x = '答案卷（仅答案无题干）'
        elif ps == 'noanswer' or r.get('src_noans'):
            x = '无答案卷（闸门只登记）'
        elif ps == 'review' or rid in pending:
            x = '查重挂起待确认'
        elif rid in manual:
            x = '人工出池'
        elif flags.get(rid):
            x = '质检 block 全出池'
        elif r.get('dup_of'):
            x = '重复卷'
        elif r.get('internal_only'):
            x = '内部卷'
        elif r.get('stage') and r['stage'] not in stages and 'all' not in stages:
            x = '学段外（未进组卷池）'
        elif metrics[rid]['n_ans'] == 0:
            x = '有题但全无答案'
        else:
            x = '其他（可入池条件不满足）'
        reason[rid] = x
    return reason


def conflicts(c, limit=0):
    """同指纹在池题答案不一致：返回 [{fp, n, answers, qids}]，按组内题数降序。

    答案比较用 qa.norm_answer（Q34 同一口径）：只抹平空白/全半角标点/末尾句读，
    含【IMG:…】的原样保留。这样纯排版差异不再算冲突，图片答案仍要人工看图。
    """
    c.create_function('norm_answer', 1, qa.norm_answer, deterministic=True)
    sql = """SELECT f.fp, COUNT(*) n,
                    GROUP_CONCAT(DISTINCT norm_answer(TRIM(COALESCE(q.answer,'')))) ans,
                    GROUP_CONCAT(q.id) qids
             FROM question_fp f JOIN questions q ON q.id=f.qid
             WHERE q.has_answer=1 AND q.pickable=1
             GROUP BY f.fp HAVING COUNT(DISTINCT norm_answer(TRIM(COALESCE(q.answer,''))))>1
             ORDER BY n DESC"""
    if limit:
        sql += ' LIMIT %d' % limit
    return [dict(r) for r in c.execute(sql)]


def report(c):
    t0 = time.time()
    m = measure(c)
    res = {r['id']: dict(r) for r in c.execute(
        'SELECT id,name,subject,stage,grade,category,parse_status FROM resources')}
    scores = {r: score_of(d, res.get(r, {})) for r, d in m.items()}
    grades = {}
    for r, s in scores.items():
        grades[grade_of(s)] = grades.get(grade_of(s), 0) + 1
    print('=== 卷级体检（%d 卷有题，%.1fs）===' % (len(m), time.time() - t0))
    for g in 'ABCD':
        print('  %s 级 %6d 卷' % (g, grades.get(g, 0)))
    zero = [r for r in m if not m[r]['n_pool']]
    print('  0 在池卷 %d（占有题卷 %.1f%%）' % (len(zero), 100.0 * len(zero) / len(m)))
    reason = classify(c, m)
    cnt = {}
    for x in reason.values():
        cnt[x] = cnt.get(x, 0) + 1
    print('=== 0 在池卷原因 ===')
    for x, n in sorted(cnt.items(), key=lambda kv: -kv[1]):
        print('  %-28s %6d' % (x, n))
    print('=== 在池题字段覆盖 ===')
    n = sum(d['n_pool'] for d in m.values())
    for label, key in [('解析', 'n_pool_anl'), ('知识点', 'n_pool_kp')]:
        have = sum(d.get(key, 0) or 0 for d in m.values())
        print('  %-8s 缺 %6d / %d (%.1f%%)' % (label, n - have, n, 100.0 * (n - have) / n))
    cf = conflicts(c)
    print('=== 答案冲突 ===')
    print('  同指纹在池题答案不一致：%d 组，涉及 %d 题' %
          (len(cf), sum(x['n'] for x in cf)))
    for x in cf[:8]:
        print('    %-20s %2d 题  答案 %s' % (x['fp'][:20], x['n'], (x['ans'] or '')[:70]))


def dump_csv(c):
    m = measure(c)
    reason = classify(c, m)
    res = {r['id']: dict(r) for r in c.execute(
        'SELECT id,name,subject,stage,parse_status FROM resources')}
    p1 = os.path.join(OUT, 'vol_zero_pool.csv')
    with open(p1, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['rid', 'name', 'subject', 'stage', 'parse_status', 'n', 'n_ans', 'reason'])
        for rid in sorted(reason):
            d, r = m[rid], res.get(rid, {})
            w.writerow([rid, r.get('name', ''), r.get('subject', ''), r.get('stage', ''),
                        r.get('parse_status', ''), d['n'], d['n_ans'], reason[rid]])
    cf = conflicts(c)
    p2 = os.path.join(OUT, 'vol_answer_conflicts.csv')
    with open(p2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['fp', 'n', 'answers', 'qids'])
        for x in cf:
            w.writerow([x['fp'], x['n'], x['ans'], x['qids']])
    print('导出：%s（%d 行）' % (p1, len(reason)))
    print('导出：%s（%d 行）' % (p2, len(cf)))


def init(c):
    ensure(c)
    m = measure(c)
    res = {r['id']: dict(r) for r in c.execute('SELECT id,stage FROM resources')}
    reason = classify(c, m)
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    rows = []
    for rid, d in m.items():
        s = score_of(d, res.get(rid, {}))
        g = grade_of(s)
        why = reason.get(rid) or ('A/B/C' if d['n_pool'] else '')
        rows.append((rid, d['n'], d['n_ans'], d['n_pool'], d['n_anl'], d['n_kp'],
                     d['n_img'], d.get('n_imgmiss', 0), d['ans_rate'], d['pool_rate'],
                     d['anl_rate'], d['kp_rate'], s, g, why, now))
    c.executemany('INSERT OR REPLACE INTO volume_health VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)', rows)
    c.commit()
    print('volume_health 写入 %d 卷' % len(rows))
    for r in c.execute('SELECT grade, COUNT(*) c FROM volume_health GROUP BY grade ORDER BY grade'):
        print('  %s 级 %d 卷' % (r['grade'], r['c']))


def refresh_rid(c, rid):
    """入库后增量刷新单卷体检（供 ingest.save_questions 调用，同一事务连接）。"""
    ensure(c)
    m = measure(c, rid)
    if rid not in m:
        c.execute('DELETE FROM volume_health WHERE rid=?', (rid,))
        return None
    d = m[rid]
    s = score_of(d, {})
    g = grade_of(s)
    c.execute('INSERT OR REPLACE INTO volume_health VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
              (rid, d['n'], d['n_ans'], d['n_pool'], d['n_anl'], d['n_kp'],
               d['n_img'], d.get('n_imgmiss', 0), d['ans_rate'], d['pool_rate'],
               d['anl_rate'], d['kp_rate'], s, g, '',
               time.strftime('%Y-%m-%d %H:%M:%S')))
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--report', action='store_true')
    ap.add_argument('--csv', action='store_true')
    ap.add_argument('--init', action='store_true')
    ap.add_argument('--rid', type=int)
    a = ap.parse_args()
    c = conn()
    if a.rid:
        ensure(c)
        m = measure(c, a.rid)
        if a.rid not in m:
            print('卷 %d 没有题' % a.rid)
            return
        d = m[a.rid]
        print(json.dumps(d, ensure_ascii=False, indent=2))
        print('score=%d grade=%s' % (score_of(d, {}), grade_of(score_of(d, {}))))
    elif a.init:
        init(c)
    elif a.csv:
        dump_csv(c)
    else:
        report(c)


if __name__ == '__main__':
    main()
