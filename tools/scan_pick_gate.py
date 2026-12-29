# -*- coding: utf-8 -*-
r"""scan_pick_gate.py —— 组卷闸候选判据干跑
统计每条在 pickable=1 池内命中的题数、卷数，并抽样，用于评估误伤。
"""
import sqlite3, sys, random

DB = r'E:\jin\netclass\data\app.db'
FF = "char(65533)"

RULES = [
    ('A1 精确 - + -', "(%s.stem LIKE '%%- + -%%')"),
    ('A2 精确 + - +', "(%s.stem LIKE '%%+ - +%%')"),
    ('B 半角空括号( )', "(%s.stem LIKE '%%( )%%')"),
    ('C ° 与字之间有空格且无“度”', "((%s.stem LIKE '%% °%%' OR %s.stem LIKE '%%° %%') AND %s.stem NOT LIKE '%%度%%')"),
    ('D √ 后接空格', "(%s.stem LIKE '%%√ %%')"),
    ('E 含替换符', "(%s.stem LIKE '%%' || char(65533) || '%%')"),
    ('F 【IMG 数与 images 不符',
     ("((length(%s.stem)-length(replace(%s.stem,'【IMG:','')))/6 <>"
      " CASE WHEN COALESCE(%s.images,'') IN ('','[]') THEN 0"
      " ELSE (length(%s.images)-length(replace(%s.images,'\"','')))/2 END)")),
]


def main():
    c = sqlite3.connect(DB, timeout=300); c.text_factory = str
    cur = c.cursor()
    base = "SELECT COUNT(*), COUNT(DISTINCT %s.resource_id) FROM questions %s WHERE %s.pickable=1 AND "
    total = cur.execute("SELECT COUNT(*) FROM questions q WHERE q.pickable=1").fetchone()[0]
    print('池内 pickable=1 共 %d 题\n' % total)
    for name, sql in RULES:
        n = sql.count('%s')
        params = tuple(['q'] * n)
        try:
            q = "SELECT COUNT(*), COUNT(DISTINCT q.resource_id) FROM questions q WHERE q.pickable=1 AND " + (sql % params)
            cnt, vols = cur.execute(q).fetchone()
        except Exception as e:
            print('%-26s  SQL错误: %s' % (name, e)); continue
        print('%-26s 命中 %7d 题 / %5d 卷  (%.2f%%)' % (name, cnt, vols, 100.0 * cnt / total))
        # 抽样
        q2 = ("SELECT q.id, substr(replace(q.stem,char(10),' '),1,90) FROM questions q"
              " WHERE q.pickable=1 AND " + (sql % params) + " LIMIT 6")
        for r in cur.execute(q2):
            print('     #%s %s' % (r[0], r[1]))
        print()


if __name__ == '__main__':
    main()
