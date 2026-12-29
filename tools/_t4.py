import sqlite3,re,sys
sys.stderr=open('nul','w')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
print('=== 734772 库内前4题（PUA%6.41 的卷）')
for x in c.execute("select id,seq,stem,answer from questions where resource_id=734772 order by seq limit 4"):
    print('#%s seq%s' % (x[0],x[1]))
    print('   ',re.sub(r'\s+',' ',x[2])[:160])
    print('    ans:',re.sub(r'\s+',' ',x[3] or '')[:60])
print()
print('=== 18066 库内前3题（PUA%3.35）')
for x in c.execute("select id,seq,stem from questions where resource_id=18066 order by seq limit 3"):
    print('#%s seq%s' % (x[0],x[1]),re.sub(r'\s+',' ',x[2])[:150])
print()
r=c.execute("select path from resources where id=734772").fetchone()[0]
import fitz
d=fitz.open(r); t=d[0].get_text('text')
print('=== PDF 第1页原文（前400字）')
print(repr(t[:400]))
