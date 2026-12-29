import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
ED=[('北师大','北师大版'),('北师大版','北师大版'),('人教','人教版'),('华师','华师大版'),('苏科','苏科版'),
    ('湘教','湘教版'),('冀教','冀教版'),('浙教','浙教版'),('沪科','沪科版'),('青岛','青岛版'),('北京版','北京版'),
    ('沪教','沪教版（五四制）'),('鲁教','鲁教版（五四制）')]
rows=cur.execute("""select distinct r.id, r.path, coalesce(r.edition,'') from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and q.stem like '%勾股%'""").fetchall()
print('含勾股题的去重卷', len(rows))
pat_ch=re.compile(r'第\s*([0-9]{1,2})\s*[章单元]')
pat_sp=re.compile(r'专题\s*([0-9]{1,2})\.[0-9]')
for ed_key, ed_name in [('北师大','北师大版'),('人教','人教版'),('华师','华师大版'),('苏科','苏科版'),('湘教','湘教版'),('冀教','冀教版'),('北京版','北京版'),('浙教','浙教版')]:
    ch=collections.Counter(); sp=collections.Counter(); vol=collections.Counter(); n=0
    for rid,path,ed in rows:
        t=path or ''
        if ed_key not in t: continue
        n+=1
        m=pat_ch.search(t); 
        if m: ch[m.group(1)]+=1
        m2=pat_sp.search(t)
        if m2: sp[m2.group(1)]+=1
        for v in ('七上','七下','八上','八下','九上','九下'):
            if v in t: vol[v]+=1
    print('==', ed_name, '含关键词卷', n, '| 第N章', ch.most_common(5), '| 专题N.x', sp.most_common(5), '| 册', vol.most_common(3))
