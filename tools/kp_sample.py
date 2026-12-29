# -*- coding: utf-8 -*-
"""知识点抽检取样：5 个知识点各 20 题（随机，可复跑）"""
import sqlite3, json, csv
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

c = sqlite3.connect(DB, timeout=90); c.text_factory = str; cur = c.cursor()
out = []
for kp, subs in TARGET:
    groups, params = [], []
    for s in subs:
        for g in BY[s]['keywords']:
            parts = [p.strip() for p in g.split('+') if p.strip()]
            groups.append('(' + ' and '.join(['q.stem like ?'] * len(parts)) + ')')
            params += ['%' + p + '%' for p in parts]
    cond = ' or '.join(groups)
    rows = cur.execute(f"""select q.id, q.qtype, substr(replace(q.stem,char(10),' '),1,150), r.name
        from questions q join resources r on r.id=q.resource_id
        where q.pickable=1 and r.subject='数学' and ({cond}) order by random() limit 20""", params).fetchall()
    for i, (qid, qt, stem, rn) in enumerate(rows, 1):
        out.append([kp, i, qid, qt, stem, rn])
    print(kp, len(rows), flush=True)

p = r'E:\jin\netclass\data\export\_kp_sample_raw.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow(['知识点', '序号', '题id', '题型', '题干', '卷名']); w.writerows(out)
print('saved', p, len(out))
