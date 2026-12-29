import sqlite3,re,requests
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
stem=('计算：\n'
 '(1) (√24 + √(1/2)) − 2√(1/8) − √6；\n'
 '(2) √3(√2 − √3) + (√2 − √3)²．')
ana=('(1) 先把每项化成最简二次根式：√24 = 2√6，√(1/2) = √2/2，2√(1/8) = 2 × √2/4 = √2/2．\n'
 '所以原式 = 2√6 + √2/2 − √2/2 − √6 = √6．\n'
 '(2) 先展开：√3(√2 − √3) = √6 − 3；\n'
 '(√2 − √3)² = 2 − 2√6 + 3 = 5 − 2√6．\n'
 '所以原式 = (√6 − 3) + (5 − 2√6) = 2 − √6．')
cur.execute("update questions set stem=?,analysis=?,qtype='solve' where id=1965441",(stem,ana)); c.commit()
print('ok')
print('=== 全卷19-25 现状')
for x in cur.execute("select id,seq,qtype,length(stem),length(coalesce(answer,'')),length(coalesce(analysis,'')),pickable,substr(replace(stem,char(10),' | '),1,100) from questions where resource_id=738486 and seq>=19 order by seq"):
    print(x)
