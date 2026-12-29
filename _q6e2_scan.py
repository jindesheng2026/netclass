# -*- coding: utf-8 -*-
"""六题同族扫描"""
import sys, re, csv, json
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\解析错误6题_同族_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')

    # A：选项/题干尾部黏教案标注
    a = c.execute("""select id,resource_id,seq,qtype,stem,options from questions where pickable=1
                     and (options like '%考查目的%' or options like '%考查意图%' or options like '%命题意图%'
                          or stem like '%考查目的%' or stem like '%考查意图%')
                  """).fetchall()
    print('A 教案标注混入:', len(a))

    # B：选项项尾部「空格+一串 3 个以上单数字」= 分式分子分母被抖落
    pat = re.compile(u'\\s(?:[0-9]\\s){3,}$')
    b = c.execute("select id,resource_id,seq,qtype,options from questions where pickable=1 and options like '% %' and options like '%1%'").fetchall()
    bh = []
    for r in b:
        try:
            op = json.loads(r[5] or '[]')
        except Exception:
            continue
        if any(pat.search(x or '') for x in op):
            bh.append(r)
    print('B 选项尾部数字串:', len(bh), '/ 候选', len(b))

    # C：题干「单项式…是同类项」但缺上标（无 ^ 也无 ³ 等）
    c1 = c.execute("""select count(*) from questions where pickable=1
                      and stem like '%同类项%' and stem like '%单项式%'
                      and stem not like '%^%' and stem not like '%²%' and stem not like '%³%'""").fetchone()[0]
    print('C 同类项题缺上标:', c1)

    # D：题干有「方程组…有相同的解」但 stem 里「{」只出现 1 次或 0 次
    d = c.execute("""select id,resource_id,seq,stem from questions where pickable=1
                     and (stem like '%有相同的解%' or stem like '%同解%')""").fetchall()
    dh = [r for r in d if (r[3] or '').count('{') <= 1]
    print('D 同解题方程缺失:', len(dh), '/ 候选', len(d))

    # E：题干含「把下列各数的序号填入」但列号行没有分式
    e = c.execute("""select count(*) from questions where pickable=1
                     and stem like '%把下列各数的序号%'""").fetchone()[0]
    print('E 数分类题:', e)

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['族', '题号', '卷ID', '题序', 'qtype', '摘要'])
        for r in a:
            w.writerow(['A 教案标注', r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' ')[:60] + ' || ' + (r[5] or '')[:90]])
        for r in bh:
            w.writerow(['B 分式尾串', r[0], r[1], r[2], r[3], (r[5] or '')[:110]])
        for r in d:
            if r in dh:
                w.writerow(['D 同解缺方程', r[0], r[1], r[2], '', (r[3] or '').replace('\n', ' ')[:110]])
    print('清单 →', OUT)
