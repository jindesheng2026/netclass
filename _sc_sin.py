# -*- coding: utf-8 -*-
import sys, re, collections
sys.path.insert(0,r'E:\jin\netclass')
import db
PATS={
 'sin2角度(30/45/60/90)': r'sin2(30|45|60|90)°',
 'cos2角度': r'cos2(30|45|60|90)°',
 'tan2角度': r'tan2(30|45|60|90)°',
 'sin2大写/希腊': r'sin2[αβAB]',
 'cos2大写/希腊': r'cos2[αβAB]',
 'sin2小写x': r'sin2x',
 'sin2任意数字': r'sin2\d',
}
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like '%sin2%' or stem like '%cos2%' or stem like '%tan2%')").fetchall()
    print('含 sin2/cos2/tan2 共',len(rows))
    hit=collections.defaultdict(set)
    for qid,st,an,al in rows:
        t=(st or '')+' '+(an or '')+' '+(al or '')
        for k,p in PATS.items():
            if re.search(p,t): hit[k].add(qid)
    for k in PATS: print(' ',k,len(hit[k]))
    # sin2小写x 明细（反例）
    print('--- sin2x 明细 ---')
    for qid in list(hit['sin2小写x'])[:10]:
        r=c.execute('select substr(stem,1,180) from questions where id=?',[qid]).fetchone()
        print(' ',qid,(r[0] or '').replace('\n','\\n')[:160])
