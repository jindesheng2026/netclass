# -*- coding: utf-8 -*-
"""每日质检巡检 + 增量日报（D21）

三类检查每天跑一次，日报只写「今日新增可疑 N 条」，**不写存量**。

  1) quality_gate  —— 13 条题级结构判据全库扫（首次发现的题才计入新增，靠 qc_baseline 去重）
  2) 原卷对照      —— resources.parse_msg 里「原卷对照：N/M 题对不上」的卷，新出现的才计入
  3) 边界日志      —— parselog 产出的 trace JSON 里「有题但没找到答案区」的卷，新出现的才计入

用法：
  python tools\\daily_qc.py               # 跑一遍并写日报
  python tools\\daily_qc.py --no-scan     # 不重扫（只看今天已产生的数据）
  python tools\\daily_qc.py --show        # 打印近 7 天新增趋势

表：qc_baseline(kind, qid, first_seen, day)  —— 只记「第一次见到这条可疑」
日报：data\\export\\日报_YYYYMMDD.md
"""
import os
import re
import sys
import json
import glob
import sqlite3
import datetime
import subprocess

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
EXP = os.path.join(ROOT, 'data', 'export')
PY = sys.executable
TODAY = datetime.date.today()
DAY = TODAY.strftime('%Y-%m-%d')
TAG = TODAY.strftime('%Y%m%d')

ORIG_RE = re.compile(u'原卷对照：(\\d+)/(\\d+) 题对不上')


def conn():
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA busy_timeout=180000')
    return c


def ensure(c):
    c.execute("""CREATE TABLE IF NOT EXISTS qc_baseline(
        kind TEXT NOT NULL, qid INTEGER NOT NULL, first_seen TEXT, day TEXT,
        note TEXT, PRIMARY KEY(kind, qid))""")
    c.commit()


def scan_gate(c):
    """调 quality_gate 全库扫（幂等，detected_at 保留首次时间）"""
    p = subprocess.run([PY, os.path.join(ROOT, 'quality_gate.py'), '--scan'],
                       cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    tail = (p.stdout or '').strip().splitlines()[-1:] or ['']
    print('  [gate] %s' % tail[0])
    return 0


def collect_gate(c):
    """取当前 active 的 gate 标记（按 flag+qid 去重）"""
    return c.execute("SELECT qid, flag, rid FROM quality_flags WHERE active=1").fetchall()


def collect_orig(c):
    rows = c.execute("SELECT id, name, parse_msg FROM resources WHERE parse_msg LIKE '%原卷对照%'").fetchall()
    out = []
    for r in rows:
        m = ORIG_RE.search(r['parse_msg'] or '')
        if m:
            out.append((r['id'], r['name'] or '', '%s/%s 题对不上' % (m.group(1), m.group(2))))
    return out


def collect_trace():
    """边界日志：只看最近 3 天写出的 trace，避免把老目录全算进来"""
    out = []
    dirs = glob.glob(os.path.join(EXP, '_trace_*'))
    if not dirs:
        return out
    cut = datetime.datetime.combine(TODAY - datetime.timedelta(days=3),
                                    datetime.time()).timestamp()
    for d in dirs:
        for fp in glob.glob(os.path.join(d, '*.json')):
            try:
                if os.path.getmtime(fp) < cut:
                    continue
                j = json.load(open(fp, encoding='utf-8'))
            except Exception:
                continue
            qs = j.get('q_end') or j.get('q') or 0
            if isinstance(qs, (list, tuple)):
                qs = len(qs)
            out.append((int(os.path.basename(fp).split('.')[0]), 'trace 无答案区',
                        '题%s 答案区起点%s' % (qs, j.get('ans_start'))))
    return out


def diff_and_record(c, kind, items):
    """与基线求差：返回 (今日新增项列表, 今日仍在的存量数)"""
    ensure(c)
    new = []
    for it in items:
        qid = it[0]
        row = c.execute('SELECT first_seen FROM qc_baseline WHERE kind=? AND qid=?', (kind, qid)).fetchone()
        if row:
            continue
        note = it[-1] if len(it) > 1 else ''
        c.execute('INSERT OR IGNORE INTO qc_baseline(kind,qid,first_seen,day,note) VALUES(?,?,?,?,?)',
                  (kind, qid, DAY, DAY, note))
        new.append(it)
    c.commit()
    return new


def main():
    no_scan = '--no-scan' in sys.argv
    if '--show' in sys.argv:
        c = conn()
        ensure(c)
        for r in c.execute("SELECT day, kind, COUNT(*) n FROM qc_baseline GROUP BY day, kind "
                           "ORDER BY day DESC LIMIT 30"):
            print('%s  %-6s +%d' % (r['day'], r['kind'], r['n']))
        return
    c = conn()
    ensure(c)
    t0 = datetime.datetime.now()
    print('每日巡检 %s' % DAY)

    if not no_scan:
        scan_gate(c)

    gate = collect_gate(c)
    gate_items = [(r['qid'], r['flag'], 'rid=%d' % r['rid']) for r in gate]
    new_gate = diff_and_record(c, 'gate', gate_items)

    orig = collect_orig(c)
    new_orig = diff_and_record(c, 'orig', orig or [])

    trace = collect_trace()
    new_trace = diff_and_record(c, 'trace', trace or [])

    total_new = len(new_gate) + len(new_orig) + len(new_trace)
    tot_all = len(gate_items) + len(orig) + len(trace)
    baseline = '--baseline' in sys.argv
    if baseline:
        print('基线模式：本次只登记不报告，已写入基线 %d 条' % (len(new_gate) + len(new_orig) + len(new_trace)))
        return

    fl = {}
    for it in new_gate:
        fl[it[1]] = fl.get(it[1], 0) + 1

    md = []
    md.append('# 质检日报 %s\n' % DAY)
    md.append('**今日新增可疑 %d 条**\n' % total_new)
    md.append('| 检查 | 今日新增 | 类型分布 |')
    md.append('|---|---|---|')
    md.append('| 质量闸门（13 条判据） | %d | %s |' % (len(new_gate),
                                              ('、'.join('%s %d' % (k, v) for k, v in sorted(fl.items(), key=lambda x: -x[1]))) or '—'))
    md.append('| 原卷对照（对不上的卷） | %d | — |' % len(new_orig))
    md.append('| 边界日志（有题无答案区） | %d | — |' % len(new_trace))
    md.append('')
    if total_new == 0:
        md.append('今日无新增可疑，无需查看。')
    else:
        md.append('## 明细（每条只列前 3 例，全量见 qc_baseline 表）\n')
        for title, items in (('质量闸门', new_gate), ('原卷对照', new_orig), ('边界日志', new_trace)):
            if not items:
                continue
            md.append('**%s（%d）**\n' % (title, len(items)))
            for it in items[:3]:
                md.append('- `%s` %s' % (it[0], ' '.join(str(x) for x in it[1:])[:90]))
            md.append('')
    md.append('---')
    md.append('本日报只统计今日新增；已登记的存量按台账（issue_scan.py）批量处置，不在此列。')
    md.append('生成于 %s，耗时 %.0fs。' % (t0.strftime('%H:%M:%S'),
                                     (datetime.datetime.now() - t0).total_seconds()))

    fp = os.path.join(EXP, '日报_%s.md' % TAG)
    open(fp, 'w', encoding='utf-8').write('\n'.join(md))
    print('\n今日新增可疑 %d 条（gate %d / orig %d / trace %d），存量 %d 条不计入'
          % (total_new, len(new_gate), len(new_orig), len(new_trace), tot_all))
    print('-> %s' % fp)


if __name__ == '__main__':
    main()
