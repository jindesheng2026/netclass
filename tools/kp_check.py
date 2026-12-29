# -*- coding: utf-8 -*-
"""知识点关键词命中核验：支持 '-' 前缀排除；可统计可抽样
用法：python tools\kp_check.py count      # 5 个知识点命中数（改词后）
      python tools\kp_check.py sample 圆的有关性质
"""
import sqlite3, json, sys, csv
DB = r'E:\jin\netclass\data\app.db'
SEED = json.load(open(r'E:\jin\netclass\data\kp_seed.json', encoding='utf-8'))
BY = {x['kp']: x for x in SEED}

TARGET = [
    ('勾股定理', ['勾股定理']),
    ('全等三角形的性质', ['全等三角形的性质']),
    ('二次函数的图象与开口方向', ['二次函数的图象与开口方向']),
    ('一次函数的图象与性质', ['一次函数的图象与性质']),
    ('圆的有关性质', ['垂径定理', '圆心角弧弦', '圆周角', '圆内接四边形']),
]

def build(subs):
    groups, params, nots = [], [], []
    for s in subs:
        for g in BY[s]['keywords']:
            if g.startswith('-'):
                nots.append(g[1:]); continue
            parts = [p.strip() for p in g.split('+') if p.strip()]
            groups.append('(' + ' and '.join(['q.stem like ?'] * len(parts)) + ')')
            params += ['%' + p + '%' for p in parts]
    cond = ' or '.join(groups)
    for n in nots:
        cond = '(%s) and q.stem not like ?' % cond
        params.append('%' + n + '%')
    return cond, params

c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
mode = sys.argv[1] if len(sys.argv) > 1 else 'count'

if mode == 'count':
    for kp, subs in TARGET:
        cond, p = build(subs)
        n, v = cur.execute(f"""select count(*), count(distinct q.resource_id) from questions q
            join resources r on r.id=q.resource_id
            where q.pickable=1 and r.subject='数学' and ({cond})""", p).fetchone()
        print(kp, n, v)
else:
    kp = sys.argv[2]
    subs = dict(TARGET)[kp]
    cond, p = build(subs)
    rows = cur.execute(f"""select q.id, q.qtype, substr(replace(q.stem,char(10),' '),1,150), r.name
        from questions q join resources r on r.id=q.resource_id
        where q.pickable=1 and r.subject='数学' and ({cond}) order by random() limit 20""", p).fetchall()
    out = [[kp, i, x[0], x[1], x[2], x[3]] for i, x in enumerate(rows, 1)]
    path = r'E:\jin\netclass\data\export\_kp_sample_after.csv'
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerows(out)
    print('saved', path, len(out))
