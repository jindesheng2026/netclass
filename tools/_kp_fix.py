import sqlite3, csv, os
DB=r'E:\jin\netclass\data\app.db'
c=sqlite3.connect(DB, timeout=60); c.text_factory=str; cur=c.cursor()

BOOK={
 '北师大版': ('八年级上册','1','勾股定理','教材第1章；44票专题卷印证'),
 '人教版': ('八年级下册','17','勾股定理','教材第17章'),
 '北京版': ('八年级上册','12','勾股定理（12.11—12.12）','2024新教材八上第12章；原记八下16章为误，已按教材改'),
 '苏科版': ('八年级上册','3','勾股定理','教材第3章'),
 '浙教版': ('八年级上册','2','特殊三角形（含勾股定理）','八上第2章'),
 '沪教版（五四制）': ('八年级上册','22','直角三角形（22.3勾股定理）','2024新教材；旧沪教版(上海)为八上19.9'),
 '华师大版': ('八年级上册','13','勾股定理','2024新教材第13章；旧版(2013)为第14章'),
 '冀教版': ('八年级上册','17','特殊三角形（17.3勾股定理）','八上第17章'),
 '湘教版': ('八年级上册','5','直角三角形（5.2勾股定理及其逆定理）','2024新教材；旧版(2012)为八下第1章'),
 '青岛版': ('八年级上册','5','勾股定理与实数（5.1）','2025秋新教材第5章'),
 '沪科版': ('八年级下册','18','勾股定理及其逆定理','2026春新教材八下第18章；原记九上21章为误，已按教材改'),
 '鲁教版（五四制）': ('七年级上册','3','勾股定理','七上第3章'),
}
OTHER={
 '': ('','','勾股定理','路径无版本词；教材章位随版本，补标版本后自动归位'),
 '未标注版本': ('','','勾股定理','卷面/路径未写版本；同上'),
 '通用': ('','','勾股定理','跨版本汇编卷，无单一教材章位'),
 '鲁教版': ('','','勾股定理','版本名不完整（疑为五四制七上第3章），待核'),
}

rows=cur.execute("""select coalesce(r.edition,''), count(*), count(distinct r.id)
 from questions q join resources r on r.id=q.resource_id
 where q.kp='勾股定理' and q.pickable=1 group by 1""").fetchall()

cur.execute("delete from kp_dict where kp='勾股定理'")
out=[]
for ed,qn,vn in rows:
    t=BOOK.get(ed) or OTHER.get(ed) or ('','','勾股定理','待核')
    out.append(('勾股定理','数学',ed,t[0],t[1],t[2],vn,t[3]))
cur.executemany("insert into kp_dict(kp,subject,edition,term,chapter,chapter_title,vols,note) values (?,?,?,?,?,?,?,?)", out)
c.commit()

out.sort(key=lambda x:-x[6])
os.makedirs(r'E:\jin\netclass\data\export', exist_ok=True)
p=r'E:\jin\netclass\data\export\知识点_勾股定理_版本对照_20261205.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['知识点','学科','版本','册次','章号','章节名','相关卷数','备注'])
    for r in out: w.writerow(r)
print('dict rows', len(out))
for r in out: print(r)
