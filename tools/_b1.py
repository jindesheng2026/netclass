import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
for i in (1955335,1955326,1955340):
    s=cur.execute('select stem from questions where id=?',(i,)).fetchone()[0]
    print('==',i)
    print(' '.join('%s/U+%04X'%(ch,ord(ch)) for ch in s[:46] if not ch.isalnum()))
