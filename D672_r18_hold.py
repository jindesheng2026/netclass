#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""D672：R18 `formula_blank` 坏题暂出组卷池（止损），完全可逆、有备份。

背景：R18 是 gate=0 的 warn 巡检判据，qa.save 的 block 出池不会碰它；
15,944 题目前在池，学生组卷能看到塌陷的公式。按卷坐标层重建是长线工程，
先按用户口径把这批题暂踢出组卷池，等逐卷修好后再精确放回。

渠道（沿用项目既有机制，不新增规则、不改判据）：
  1) questions.pickable=0 —— 组卷 SQL 的 QUERY_WHERE 只认 q.pickable=1，立刻生效。
  2) manual_block(qid,reason,ts) —— pick_rules.cond() 末尾「人工判废名单」，
     保证重跑 tools/build_pickable.py 全量回填时这批题不会被放回来
     （tools/qc_flag.py 注释亦是同一口径）。
  只动这两处；题干/答案/解析/选项/图片/分值/quality_flags.active 一律不碰，
  flag 保留正是为了后续按卷重建后精确回池。

可逆性：
  - 备份表 _r18_hold_bak(qid,rid,old_pickable,mb_existed,at)，重复 apply 不覆盖首次旧值；
  - 整批快照 JSONL 到 data/backup/；出池清单 CSV 到 data/export/；
  - 已存在于 manual_block 的题用 INSERT OR IGNORE，不改别人写的 reason，回滚也不删它；
  - 逐题写 q_review_log（D672-HOLD / D672-UNHOLD）留痕。
  - `--restore` 按备份表精确恢复：删本批写入的 manual_block 行、把 pickable 置回旧值。

用法：
  python D672_r18_hold.py              dry-run：打印待出池规模与样本
  python D672_r18_hold.py --apply      落盘出池
  python D672_r18_hold.py --restore    全量回滚（精确恢复到出池前）
  python D672_r18_hold.py --release 12544,13619    按卷重建修好后精确回池这几题
  python D672_r18_hold.py --release @data/export/已修好.txt   从文件读题id（每行一个）
  python D672_r18_hold.py --verify     只复核当前状态
  --db <path> 可指向临时库做演练（仅测试用）
"""
import argparse
import collections
import csv
import datetime
import json
import os
import sqlite3
import sys

ROOT = 'E:/jin/netclass'
sys.path.insert(0, ROOT)
import config  # noqa: E402

DB = config.DB_PATH
EXPORT = os.path.join(ROOT, 'data', 'export')
BACKUP = os.path.join(ROOT, 'data', 'backup')
FLAG = 'formula_blank'
REASON = 'R18公式塌陷暂出池(D672,可回滚)'
BAK_TABLE = '_r18_hold_bak'
DATE_TAG = datetime.datetime.now().strftime('%Y%m%d')
CSV_PATH = os.path.join(EXPORT, 'R18_出池清单_%s.csv' % DATE_TAG)


def now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def targets(conn):
    """当前活跃 R18 且仍在池的题；实时读库，不硬编码数量。"""
    return [dict(r) for r in conn.execute(
        "SELECT f.qid, f.rid, f.sev, q.qtype, q.pickable, q.has_answer, "
        "q.stem, r.subject, r.path "
        "FROM quality_flags f JOIN questions q ON q.id=f.qid "
        "LEFT JOIN resources r ON r.id=q.resource_id "
        "WHERE f.flag=? AND f.active=1 AND q.pickable=1 ORDER BY f.qid", (FLAG,))]


def verify(conn):
    st = {}
    st['pickable=1 总数'] = conn.execute(
        'SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
    st['R18 活跃'] = conn.execute(
        'SELECT COUNT(*) FROM quality_flags WHERE flag=? AND active=1', (FLAG,)).fetchone()[0]
    st['R18 仍在池'] = conn.execute(
        "SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
        "WHERE f.flag=? AND f.active=1 AND q.pickable=1", (FLAG,)).fetchone()[0]
    st['manual_block 总数'] = conn.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
    st['manual_block 本批'] = conn.execute(
        'SELECT COUNT(*) FROM manual_block WHERE reason=?', (REASON,)).fetchone()[0]
    st['备份表行数'] = conn.execute(
        'SELECT COUNT(*) FROM %s' % BAK_TABLE).fetchone()[0] if conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?",
        (BAK_TABLE,)).fetchone()[0] else 0
    for code in ('D672-HOLD', 'D672-UNHOLD'):
        st['日志 ' + code] = conn.execute(
            'SELECT COUNT(*) FROM q_review_log WHERE code=?', (code,)).fetchone()[0]
    row = conn.execute("SELECT last_count,last_scan_at FROM issue_registry WHERE code='R18'").fetchone()
    st['registry'] = tuple(row) if row else None
    return st


def show_state(conn):
    print('--- 当前状态 ---')
    for k, v in verify(conn).items():
        print(' %-22s %s' % (k, v))


def write_files(rows, conn, bak_path):
    os.makedirs(EXPORT, exist_ok=True)
    os.makedirs(BACKUP, exist_ok=True)
    # 整批快照：只记录本次会动的两处旧值，轻量且足以精确回滚
    with open(bak_path, 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps({
                'qid': r['qid'], 'rid': r['rid'], 'old_pickable': r['pickable'],
                'mb_existed': r['mb_existed'], 'mb_reason': r['mb_reason'],
                'mb_ts': r['mb_ts'], 'flag': FLAG, 'active': 1,
                'stem_head': (r['stem'] or '')[:80],
            }, ensure_ascii=False) + '\n')
    with open(CSV_PATH, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['题id', '卷id', '题型', '学科', '旧pickable', '原在manual_block',
                    'flag', '源卷路径', '题干前80字'])
        for r in rows:
            w.writerow([r['qid'], r['rid'], r['qtype'], r['subject'] or '',
                        r['pickable'], r['mb_existed'], FLAG, r['path'] or '',
                        (r['stem'] or '')[:80].replace('\n', ' ')])
    print('备份快照:', bak_path)
    print('出池清单:', CSV_PATH, '(%d 行)' % len(rows))


def apply_hold(conn, rows):
    at = now()
    bak_path = os.path.join(BACKUP, 'd672_r18_hold_%s.jsonl'
                            % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    write_files(rows, conn, bak_path)
    conn.execute('CREATE TABLE IF NOT EXISTS %s(qid INTEGER PRIMARY KEY, rid INTEGER, '
                 'old_pickable INTEGER, mb_existed INTEGER, at TEXT)' % BAK_TABLE)
    with conn:
        # INSERT OR IGNORE：重复 apply 不覆盖首次快照的旧值
        conn.executemany('INSERT OR IGNORE INTO %s VALUES(?,?,?,?,?)' % BAK_TABLE,
                         [(r['qid'], r['rid'], r['pickable'], r['mb_existed'], at) for r in rows])
        conn.executemany('INSERT OR IGNORE INTO manual_block(qid,reason,ts) VALUES(?,?,?)',
                         [(r['qid'], REASON, at) for r in rows])
        conn.executemany('UPDATE questions SET pickable=0 WHERE id=? AND pickable=1',
                         [(r['qid'],) for r in rows])
        conn.executemany(
            'INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
            [(r['qid'], r['rid'], 'D672-HOLD', 'hold',
              'R18 公式塌陷暂出组卷池止损；flag 保留待按卷重建后精确回池；'
              'manual_block 抗 build_pickable 重跑；备份 _r18_hold_bak', 0, at) for r in rows])
    print('已出池 %d 题（%s）' % (len(rows), at))
    show_state(conn)


def restore(conn, qids=None):
    """按备份表精确回池。qids=None 全量回滚；给定集合则只回池这几题（后续按卷重建用）。"""
    if not conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name=?",
                        (BAK_TABLE,)).fetchone()[0]:
        print('无备份表，无需回滚。')
        return
    sql = 'SELECT * FROM %s' % BAK_TABLE
    args_ = ()
    if qids is not None:
        if not qids:
            print('指定题集合为空，无需处理。')
            return
        sql += ' WHERE qid IN (%s)' % ','.join('?' * len(qids))
        args_ = tuple(qids)
    bak = [dict(r) for r in conn.execute(sql, args_)]
    if not bak:
        print('备份表中没有匹配的题，无需回滚。')
        return
    print('待回池 %d 题；其中原就在 manual_block 的 %d 题只恢复 pickable、不动其原 reason'
          % (len(bak), sum(1 for r in bak if r['mb_existed'])))
    at = now()
    # 先另存一份回滚前快照，避免备份表清空后无法追溯
    rb = os.path.join(BACKUP, 'd672_r18_%s_%s.jsonl'
                      % ('restore' if qids is None else 'release',
                         datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
    with open(rb, 'w', encoding='utf-8') as f:
        for r in bak:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    fresh = [r['qid'] for r in bak if not r['mb_existed']]
    back = [r['qid'] for r in bak if r['old_pickable'] == 1]
    with conn:
        if fresh:
            conn.executemany('DELETE FROM manual_block WHERE qid=? AND reason=?',
                             [(q, REASON) for q in fresh])
        if back:
            conn.executemany('UPDATE questions SET pickable=1 WHERE id=? AND pickable=0',
                             [(q,) for q in back])
        note = ('D672 暂出池全量回滚' if qids is None else 'D672 暂出池部分回池（已按源卷重建修复）')
        conn.executemany(
            'INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)',
            [(r['qid'], r['rid'], 'D672-UNHOLD', 'unhold',
              note + '：按 _r18_hold_bak 恢复旧 pickable，并移除本批 manual_block',
              0, at) for r in bak])
        conn.executemany('DELETE FROM %s WHERE qid=?' % BAK_TABLE,
                         [(r['qid'],) for r in bak])
    print('回池完成；操作前快照:', rb)
    show_state(conn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--restore', action='store_true')
    ap.add_argument('--release', default='')
    ap.add_argument('--verify', action='store_true')
    ap.add_argument('--db', default=DB)
    args = ap.parse_args()
    conn = sqlite3.connect(args.db, timeout=180)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA busy_timeout=180000')
    if args.restore or args.release:
        qids = None
        if args.release:
            raw = args.release
            if raw.startswith('@'):
                raw = open(raw[1:], encoding='utf-8').read()
            qids = {int(x) for x in __import__('re').split(r'[,\s]+', raw.strip()) if x.strip()}
        restore(conn, qids)
        conn.close()
        return
    rows = targets(conn)
    print('活跃 R18 且仍在池：%d 题，跨 %d 卷'
          % (len(rows), len({r['rid'] for r in rows})))
    mb = {r['qid']: (r['reason'], r['ts']) for r in conn.execute(
        'SELECT qid,reason,ts FROM manual_block')}
    for r in rows:
        r['mb_existed'] = 1 if r['qid'] in mb else 0
        r['mb_reason'], r['mb_ts'] = mb.get(r['qid'], (None, None))
    print('其中原已在 manual_block：%d 题（保留其原 reason，回滚时不删）'
          % sum(r['mb_existed'] for r in rows))
    print('题型分布', dict(collections.Counter(r['qtype'] for r in rows)))
    print('学科分布', dict(collections.Counter((r['subject'] or '') for r in rows)))
    show_state(conn)
    if args.verify:
        conn.close()
        return
    for r in rows[:5]:
        print('  #%d rid=%d %s %s | %s' % (r['qid'], r['rid'], r['qtype'],
                                           r['subject'], (r['stem'] or '')[:60].replace('\n', ' ')))
    if args.apply and rows:
        apply_hold(conn, rows)
    else:
        print('[dry-run] 未落盘。加 --apply 执行出池；回滚用 --restore。')
    conn.close()


if __name__ == '__main__':
    main()
