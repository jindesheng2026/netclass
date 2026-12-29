# -*- coding: utf-8 -*-
r"""recalc_quality.py —— 按解析器同一公式重算指定卷的 quality"""
import sqlite3, json, sys

DB = r'E:\jin\netclass\data\app.db'


def recalc(c, rid):
    qs = c.execute("select qtype, options, answer from questions where resource_id=?", (rid,)).fetchall()
    if not qs:
        return None
    n_ans = sum(1 for q in qs if (q[2] or '').strip())
    choice = [q for q in qs if q[0] in ('choice', 'multi')]
    sane = 0
    for q in choice:
        try:
            o = json.loads(q[1] or '[]')
        except Exception:
            o = []
        if 2 <= len([x for x in o if str(x).strip()]) <= 5:
            sane += 1
    opt_rate = (sane / float(len(choice))) if choice else 1.0
    ans_rate = n_ans / float(len(qs))
    q_rate = min(1.0, len(qs) / 10.0)
    return int(round((0.55 * ans_rate + 0.3 * opt_rate + 0.15 * q_rate) * 100)), n_ans, len(qs), sane, len(choice)


if __name__ == '__main__':
    rid = int(sys.argv[1]) if len(sys.argv) > 1 else 26704
    c = sqlite3.connect(DB)
    old = c.execute("select quality from resources where id=?", (rid,)).fetchone()[0]
    q, n_ans, n, sane, nc = recalc(c, rid)
    print('卷%d  quality %s -> %s' % (rid, old, q))
    print('  题 %d，有答案 %d，选择 %d 中选项合理 %d' % (n, n_ans, nc, sane))
    c.execute("update resources set quality=? where id=?", (q, rid))
    c.commit()
    c.close()
