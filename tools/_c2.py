import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('=== 同卷 737858')
for r in cur.execute('select id,seq,stem,answer from questions where resource_id=737858 order by seq'):
    s=r[2] or ''
    letters=len(re.findall(r'[A-Za-z]',s)); geo=len(re.findall(r'[⊥∥≌△∠]',s))
    print(r[1],r[0],'L%d G%d'%(letters,geo),'|',re.sub(r'\s+',' ',s)[:66])
