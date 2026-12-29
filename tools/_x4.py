import sqlite3, re
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
for i in (1942111,1942115,1942116,1942123,1942124):
    r=cur.execute('select id,qtype,stem,options,answer,analysis,images from questions where id=?',(i,)).fetchone()
    print('====',i,r[1],'答案:',repr(r[4]))
    print('S:',re.sub(r'\s+',' ',r[2] or '')[:200])
    print('O:',(r[3] or '')[:160])
    print('A:',re.sub(r'\s+',' ',r[5] or '')[:200])
