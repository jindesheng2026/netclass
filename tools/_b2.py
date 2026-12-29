import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str; cur=c.cursor()
s=cur.execute('select stem from questions where id=1955340').fetchone()[0]
print(repr(s[:60]))
print(' '.join('U+%04X'%ord(ch) for ch in s[:44]))
print('V码位', [hex(ord(ch)) for ch in s if ch in 'VvⅤ∨'])
