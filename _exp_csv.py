# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
LOW=re.compile(r'[a-z]\d(?![0-9])'); UP=re.compile(r'[A-Z]\d')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    rows=c.execute('select id,seq,stem,pickable,has_answer from questions where resource_id=735578 order by seq').fetchall()
    bad=[r for r in rows if len(LOW.findall(r[2] or ''))>=2 and not UP.search(r[2] or '')]
    print('卷内',len(rows),'池内',sum(r[3] for r in rows),'有答案',sum(r[4] for r in rows),'残指数样',len(bad))
    old={r[0]:r[1] for r in c.execute('select id,seq,stem from _exp_bak').fetchall()}
    diffs=[]
    for r in rows:
        o=old.get(r[0])
        if o is not None and o!=r[2]: diffs.append((r[0],r[1],o,r[2],r[3]))
    print('实际改动',len(diffs))
    p=r'data\export\指数上标修正_735578_20261213.csv'
    def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
    with open(p,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['qid','seq','改前题干','改后题干','pickable'])
        for qid,seq,a,b,pk in diffs: w.writerow([qid,seq,clean(a),clean(b),pk])
    print('台账',p,len(diffs),'行')
    print('--- 1746794 现值 ---')
    print(c.execute('select stem,answer,pickable from questions where id=1746794').fetchone()[0])
    print('全库池内',c.execute('select sum(pickable) from questions').fetchone()[0])
