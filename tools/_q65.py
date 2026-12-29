import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
PAT_CH=re.compile(r'第\s*([0-9]{1,2})\s*章'); PAT_SP=re.compile(r'专题\s*([0-9]{1,2})\.[0-9]')
VOLS=('七上','七下','八上','八下','九上','九下')
rows=cur.execute("""select distinct r.id, r.path, r.name, coalesce(r.edition,'') from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and q.stem like '%勾股%' and coalesce(r.edition,'')<>''""").fetchall()
pair=collections.defaultdict(collections.Counter)
for rid,path,name,ed in rows:
    t=(path or '')+' '+(name or '')
    vol=''.join([v for v in VOLS if v in t][:1])
    m=PAT_CH.search(t) or PAT_SP.search(t)
    if not m: continue
    pair[ed][(vol, m.group(1), 'sp' if PAT_SP.search(t) else 'ch')]+=1
for ed in ('北师大版','人教版','华师大版','苏科版','湘教版','冀教版','北京版','浙教版','沪教版（五四制）','青岛版','沪科版','鲁教版（五四制）'):
    if ed in pair: print(ed, pair[ed].most_common(4))
