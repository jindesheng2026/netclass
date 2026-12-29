import sqlite3, re, collections
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
rows=cur.execute("""select r.id, r.path, r.name, coalesce(r.edition,''), coalesce(r.book_term,''), coalesce(r.chapter,'')
 from resources r join (select distinct resource_id from questions where pickable=1) q on q.resource_id=r.id
 where r.subject='数学'""").fetchall()
print('数学有池题的卷', len(rows))
ED=[('北师大版','北师大'),('人教版','人教'),('华师大版','华师'),('苏教版','苏教'),('苏科版','苏科'),('浙教版','浙教'),
    ('湘教版','湘教'),('冀教版','冀教'),('青岛版','青岛'),('北京版','北京版'),('沪科版','沪科'),('沪教版','沪教'),
    ('鲁教版','鲁教'),('鲁科版','鲁科'),('沪粤版','沪粤'),('教科版','教科')]
has_ed_path=0; has_vol=0; has_ch=0; ex=collections.Counter()
for rid,path,name,ed,term,ch in rows:
    t=(path or '')+' '+(name or '')
    if any(k in t for k,w in ED): has_ed_path+=1
    if re.search(r'第\s*\d+\s*[章单元]', t) or re.search(r'\b\d{1,2}\.\d{1,2}\b', t): has_ch+=1
    if re.search(r'[七八九]上|[七八九]下|上册|下册', t): has_vol+=1
print('路径/卷名含版本词', has_ed_path, '含章/节号', has_ch, '含册次', has_vol)
print('-- 现在 edition 已标', sum(1 for r in rows if r[3] and r[3]!='未标注版本'))
print('-- 现在 chapter 非0非空', sum(1 for r in rows if r[5] not in ('', '0', None)))
