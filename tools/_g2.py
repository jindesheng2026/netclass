import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); cur=c.cursor()
n1=cur.execute("update resources set edition='通用' where trim(edition)='通用版'").rowcount
n2=cur.execute("update resources set edition='' where trim(edition)='未标注版本'").rowcount
c.commit()
print('通用版→通用',n1,'卷；未标注版本→空',n2,'卷')
for v in ('通用','通用版','未标注版本'):
    print(' ',v,cur.execute("select count(*) from resources where edition=?",(v,)).fetchone()[0])
print('空版本',cur.execute("select count(*) from resources where coalesce(trim(edition),'')=''").fetchone()[0])
