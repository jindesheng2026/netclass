# -*- coding: utf-8 -*-
import sys, re, json, csv
sys.path.insert(0, r'E:\jin\netclass')
import db

OUT = r'E:\jin\netclass\data\export\解析混为题干_同族_20261214.csv'

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    # A：stem 是「错误：…注意：…」易错点讲解
    a = c.execute("""select id,resource_id,seq,qtype,stem,options,answer from questions where pickable=1
                     and stem like '%错误%' and stem like '%注意%' and options='[]'
                     and (qtype='choice' or qtype='solve')""").fetchall()
    print('A 易错点讲解当题干:', len(a))

    # B：stem 只有板块标题（长度<24 且被【】或「一、」包起，无问号无空行正文）
    b = c.execute("""select id,resource_id,seq,qtype,stem,options from questions where pickable=1
                     and length(stem)<24
                     and (stem like '%【%】%' or stem like '%一、%' or stem like '%二、%' or stem like '%三、%')""").fetchall()
    print('B 板块标题当题干:', len(b))

    # C：选项里塞【思路点拨】/【解题过程】/【解析】
    c1 = c.execute("""select id,resource_id,seq,qtype,options,analysis from questions where pickable=1
                      and options like '%思路点拨%'""").fetchall()
    print('C 选项塞【思路点拨】:', len(c1))
    c2 = c.execute("""select count(*) from questions where pickable=1 and options like '%解题过程%'""").fetchone()[0]
    c3 = c.execute("""select count(*) from questions where pickable=1 and options like '%【解析】%'""").fetchone()[0]
    print('  选项塞【解题过程】:', c2, '| 选项塞【解析】:', c3)

    # D：analysis 尾部吞下一节板块标题
    d = c.execute("""select count(*) from questions where pickable=1
                     and (analysis like '%【能力提升】%' or analysis like '%【夯实基础】%'
                          or analysis like '%【拓展提升】%' or analysis like '%【基础过关】%')""").fetchone()[0]
    print('D 解析尾吞板块标题:', d)

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['族', '题号', '卷ID', '题序', 'qtype', '摘要'])
        for r in a:
            w.writerow(['A 易错点讲解', r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' ')[:110]])
        for r in b:
            w.writerow(['B 板块标题', r[0], r[1], r[2], r[3], (r[4] or '').replace('\n', ' ')[:80]])
        for r in c1:
            w.writerow(['C 选项塞思路点拨', r[0], r[1], r[2], r[3], (r[4] or '')[:110]])
    print('清单 →', OUT)
