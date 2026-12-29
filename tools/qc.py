# -*- coding: utf-8 -*-
r"""qc.py —— 入库前置质检（解析完立即判定，不合格的整卷进闸，不再污染组卷池）

判据（任一条命中即挡）：
  fffd   题干含 U+FFFD 的题占比 > 30%      —— 字体缺 ToUnicode，字母全塌成 �
  mixopt 题干里混入 A. B. C. 选项标记 > 40% —— 选项区被并进题干，坐标错位
  short  题干正文 < 8 字的题占比 > 60%      —— 题干被切断/只有标点
  opts   选项异常（opts_bad=1）题占比 > 50% —— 选项区切分错乱

注意：**答案率不作为拦截判据**。回测显示按答案率<20% 挡卷会砍掉现有 33% 的可出卷卷
（答案不全但题干可用的卷在题库里是常态），答案率交给 quality 分数排序处理。

用法：
  python tools\qc.py <卷id> [...]   只判定不写库
  python tools\qc.py --backtest     全库回测：现有可出卷卷若过质检会挡掉多少
"""
import sys, sqlite3, os

DB = r'E:\jin\netclass\data\app.db'

# 阈值：改动前必须重跑 --backtest 看误杀
TH_FFFD = 0.30
TH_SHORT = 0.60
TH_MIX = 0.40
TH_OPTS = 0.50
MIN_Q = 5          # 少于 5 题不做答案率判定


def _mixopt(stem):
    """题干里同时出现 A. / B. / C. 选项标记 —— 选项被并进题干了"""
    if not stem:
        return False
    return ('A.' in stem or 'A．' in stem) and ('B.' in stem or 'B．' in stem) \
        and ('C.' in stem or 'C．' in stem)


def stats(conn, rid):
    qs = conn.execute(
        "select stem, has_answer, opts_bad from questions where resource_id=?", (rid,)).fetchall()
    n = len(qs)
    if not n:
        return None
    fffd = sum(1 for s, _, _ in qs if s and '\ufffd' in s)
    short = sum(1 for s, _, _ in qs if len((s or '').strip()) < 8)
    ans = sum(1 for _, a, _ in qs if a)
    opts = sum(1 for _, _, ob in qs if ob)
    mix = sum(1 for s, _, _ in qs if _mixopt(s))
    return {'n': n, 'fffd': fffd, 'short': short, 'ans': ans, 'opts': opts, 'mix': mix,
            'fffd_r': fffd / n, 'short_r': short / n, 'ans_r': ans / n,
            'opts_r': opts / n, 'mix_r': mix / n}


def check(conn, rid):
    """返回 (ok, reason, detail, st)"""
    st = stats(conn, rid)
    if st is None:
        return (False, 'empty', '0 题', None)
    n = st['n']
    if st['fffd_r'] > TH_FFFD:
        return (False, 'fffd', '%d/%d 题含�' % (st['fffd'], n), st)
    if st['mix_r'] > TH_MIX:
        return (False, 'mixopt', '%d/%d 题选项混入题干' % (st['mix'], n), st)
    if n >= 4 and st['opts_r'] > TH_OPTS:
        return (False, 'opts', '%d/%d 题选项异常' % (st['opts'], n), st)
    if st['short_r'] > TH_SHORT:
        return (False, 'short', '%d/%d 题题干<8字' % (st['short'], n), st)
    return (True, '', '', st)


def apply(conn, rid, status):
    """解析完调用：不合格则整卷进闸并清零 pickable。返回 (ok, reason)"""
    if status == 'failed':
        # 解析失败 = 只抓出零星几道题，题本身不可信，一律不进池
        conn.execute(
            "insert or ignore into pool_block(rid, level, reason, added, active, note) values(?,?,?,datetime('now','localtime'),1,?)",
            (rid, 'Q', 'qc:parsefailed', '解析失败'))
        conn.execute("update questions set pickable=0 where resource_id=?", (rid,))
        return (False, 'parsefailed')
    if status not in ('parsed', 'noanswer'):
        return (True, '')
    ok, reason, detail, st = check(conn, rid)
    if ok:
        conn.execute("update pool_block set active=0 where rid=? and reason like 'qc:%'", (rid,))
        return (True, '')
    conn.execute(
        "insert or ignore into pool_block(rid, level, reason, added, active, note) values(?,?,?,datetime('now','localtime'),1,?)",
        (rid, 'Q', 'qc:' + reason, detail))
    conn.execute("update questions set pickable=0 where resource_id=?", (rid,))
    return (False, reason)


def main():
    c = sqlite3.connect(DB)
    if '--backtest' in sys.argv:
        rows = c.execute("""select r.id, r.name from resources r
                            where coalesce(trim(r.dup_of),'')=''
                              and coalesce(trim(r.stage),'') in ('小学','初中')
                              and exists(select 1 from questions q where q.resource_id=r.id and q.pickable=1)
                              and not exists(select 1 from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1)""").fetchall()
        print('回测对象：池内可出卷、未进闸 %d 卷' % len(rows))
        hit = {}
        for rid, name in rows:
            ok, reason, detail, st = check(c, rid)
            if not ok:
                hit.setdefault(reason, []).append((rid, name, detail))
        total = 0
        for k in ('fffd', 'opts', 'ans', 'short', 'empty'):
            v = hit.get(k, [])
            total += len(v)
            print('  %-6s 会挡 %5d 卷   %s' % (k, len(v), '；'.join('%d %s' % (x[0], x[2]) for x in v[:3])))
        print('合计会挡 %d 卷（占 %.2f%%）' % (total, 100.0 * total / max(1, len(rows))))
        import csv
        out = r'E:\jin\netclass\data\export\质检回测_20261205.csv'
        with open(out, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['卷id', '卷名', '命中项', '详情'])
            for k, v in hit.items():
                for rid, name, detail in v:
                    w.writerow([rid, name, k, detail])
        print('明细 -> %s' % out)
        c.close()
        return

    ids = [int(x) for x in sys.argv[1:] if x.isdigit()]
    if not ids:
        print(__doc__)
        return
    for rid in ids:
        ok, reason, detail, st = check(c, rid)
        print('卷%-7d %s %-6s %s   %s' % (
            rid, 'PASS' if ok else 'BLOCK', reason, detail,
            '' if not st else 'n=%d ans=%d fffd=%d short=%d' % (st['n'], st['ans'], st['fffd'], st['short'])))
    c.close()


if __name__ == '__main__':
    main()
