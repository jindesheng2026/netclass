# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=[]
    for qid,st in c.execute("select id,stem from questions where pickable=1 and stem like '%分式%'"):
        if not st: continue
        s=st.replace('\n',' ').strip()
        if u'IMG' in s or u'FIG' in s: continue
        if not re.search(u'分式[\\s\\u3000]*的', s): continue
        tail=re.sub(u'[\\s\\u3000]+',' ',s)
        if not (re.search(u'[A-Za-z0-9＋+\\-−×÷≠≤≥=]', tail[-16:]) and not re.search(u'[？?）)]$', tail[-4:])): continue
        # 取「分式」之后的部分作为残片区
        frag=tail[tail.find(u'分式'):][:80]
        has_letter=bool(re.search(u'[A-Za-z]',frag))
        has_n=bool(re.search(u'[nN]',frag))
        pure=bool(re.search(u'[\\d]',frag)) and not has_letter
        rows.append([qid,'纯数字' if pure else ('含n' if has_n else '其他字母'),frag])
    from collections import Counter
    print(Counter(r[1] for r in rows))
    print('合计',len(rows))
    for r in rows[:10]: print(r[0],r[1],'|',r[2][:70])
    with open(r'E:\jin\netclass\data\export\分式内容丢失_分类_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','类型','分式之后残片']); wr.writerows(rows)
