# -*- coding: utf-8 -*-
"""待重解析队列（D400）

用途：把「库比引擎旧」这件事变成可查询、可排序、可执行的队列，而不是靠老师
报题一条条发现。

用法：
    python stale.py                    总览：多少卷 / 多少 stale / 学段学科分布
    python stale.py --list 30          列出最值得先重跑的 30 卷
    python stale.py --queue 200        导出队列 JSON（data/export/stale_queue.json）
    python stale.py --detail           打印各模块指纹，定位 version 变更来源

判定：
    parser_ver 为空（历史卷，从未记录版本）→ stale / 原因「历史卷」
    parser_ver != 当前指纹                → stale / 原因「版本不符」
    parser_ver == 当前指纹                → fresh

优先级（先跑哪些）：初中 > 小学 > 高中；数学 > 物理 > 化学 > 其它；
有题且在池（pickable）多的优先；导出版/教师版优先于纯学生版。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import db
import engines

VER = engines.fingerprint()

STAGE_ORDER = {'初中': 0, '小学': 1, '高中': 2}
SUBJ_ORDER = {'数学': 0, '物理': 1, '化学': 2}

# 禁跑名单（D402）：这些卷是口算题卡 / 竖式页，整卷没有题号，每行 5 道算式
# 当前引擎只认带题号的行，重解析会得到 0 题 —— 库里那些上千道题是更早版本
# 逐条切出来的，一旦重跑就全灭。实测样例：卷35005 库 2824 题 → 重解析 0 题。
BLOCK_RE = __import__('re').compile(r'口算|题卡|竖式')


def blocked(r):
    return bool(BLOCK_RE.search(r.get('name') or ''))


def _prio(r):
    """越小越先跑"""
    return (
        STAGE_ORDER.get(r.get('stage') or '', 5),
        SUBJ_ORDER.get(r.get('subject') or '', 5),
        0 if ('解析' in (r.get('name') or '') or '教师' in (r.get('name') or '')) else 1,
        -(r.get('question_count') or 0),
        r.get('id') or 0,
    )


def scan(kind=None, limit=None, include_blocked=False):
    """kind: None=全部 / 'null'=历史卷 / 'diff'=版本不符 / 'blocked'=只看禁跑卷"""
    sql = """SELECT id, name, stage, grade, subject, ext, question_count, answer_count,
                    parse_status, parser_ver
             FROM resources
             WHERE question_count > 0 AND parse_status IN ('parsed','noanswer')"""
    if kind == 'null':
        sql += ' AND parser_ver IS NULL'
        args = ()
    elif kind == 'diff':
        sql += ' AND parser_ver IS NOT NULL AND parser_ver <> ?'
        args = (VER,)
    else:
        sql += ' AND (parser_ver IS NULL OR parser_ver <> ?)'
        args = (VER,)
    rows = db.qall(sql, args)
    if kind == 'blocked':
        rows = [r for r in rows if blocked(r)]
    elif not include_blocked:
        rows = [r for r in rows if not blocked(r)]
    rows.sort(key=_prio)
    if limit:
        rows = rows[:limit]
    return rows


def overview():
    with db.db() as conn:
        conn.execute('PRAGMA busy_timeout=900000')
        tot = conn.execute("SELECT COUNT(*) FROM resources WHERE question_count>0 "
                           "AND parse_status IN ('parsed','noanswer')").fetchone()[0]
        nullc = conn.execute("SELECT COUNT(*) FROM resources WHERE question_count>0 "
                             "AND parse_status IN ('parsed','noanswer') AND parser_ver IS NULL").fetchone()[0]
        diffc = conn.execute("SELECT COUNT(*) FROM resources WHERE question_count>0 "
                             "AND parse_status IN ('parsed','noanswer') AND parser_ver IS NOT NULL "
                             "AND parser_ver<>?", (VER,)).fetchone()[0]
        freshc = tot - nullc - diffc
        q_in = conn.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
    print('当前引擎指纹：%s' % VER)
    print('%-14s %s' % ('有题卷总数', tot))
    print('%-14s %s  (历史卷，从未记录版本)' % ('stale', nullc + diffc))
    print('  其中 历史卷   %s' % nullc)
    print('  其中 版本不符 %s' % diffc)
    print('%-14s %s' % ('fresh', freshc))
    print('在池题数       %s' % q_in)
    b = scan(kind='blocked')
    print('禁跑卷         %d 卷 / %d 题（口算·题卡·竖式，重解析会归零，已剔除）'
          % (len(b), sum(x['question_count'] or 0 for x in b)))
    rows = scan(kind='null')
    from collections import Counter
    cs = Counter((r.get('stage') or '未标', r.get('subject') or '未标') for r in rows)
    print('\n历史卷按学段·学科（前 12）：')
    for (st, sj), n in cs.most_common(12):
        print('  %-4s %-4s %d' % (st, sj, n))


def show(n=30):
    rows = scan(limit=n)
    print('待重解析（按优先级，前 %d 卷）：' % n)
    print('%-9s %-6s %-4s %-4s %-5s %-6s %s' % ('卷ID', '状态', '学段', '学科', '题数', '版本', '卷名'))
    for r in rows:
        print('%-9s %-6s %-4s %-4s %-6s %-8s %s' % (
            r['id'], r['parse_status'], r.get('stage') or '-', r.get('subject') or '-',
            r.get('question_count') or 0, r.get('parser_ver') or 'NULL',
            (r.get('name') or '')[:46]))


def dump_queue(n=200, out=None):
    rows = scan(limit=n)
    out = out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              'data', 'export', 'stale_queue.json')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    payload = {'engine': VER, 'built_at': __import__('time').strftime('%Y-%m-%d %H:%M:%S'),
               'count': len(rows),
               'items': [{'id': r['id'], 'name': r.get('name'), 'stage': r.get('stage'),
                          'subject': r.get('subject'), 'ext': r.get('ext'),
                          'question_count': r.get('question_count'),
                          'parser_ver': r.get('parser_ver')} for r in rows]}
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print('已导出 %d 卷 → %s' % (len(rows), out))


def detail():
    print('当前引擎指纹：%s' % VER)
    for fn, h in engines.detail():
        print('  %-18s %s' % (fn, h))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        overview()
    elif a[0] == '--list':
        show(int(a[1]) if len(a) > 1 else 30)
    elif a[0] == '--queue':
        dump_queue(int(a[1]) if len(a) > 1 else 200)
    elif a[0] == '--detail':
        detail()
    else:
        print(__doc__)
