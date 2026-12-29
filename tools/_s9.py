import sqlite3,re,sys
sys.path.insert(0,r'E:\jin\netclass\tools')
from symbol_map import SYMBOL,MT_EXTRA
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str
def dec(t,tab):
    return ''.join(tab.get(ord(ch)-0xF000,ch) if 0xF020<=ord(ch)<=0xF0FF else ch for ch in t)
rows=c.execute("select id,seq,stem from questions where resource_id=738216 order by seq").fetchall()
print('=== 738216 用 MT_EXTRA 表（该卷 F056=△）')
for qid,seq,s in rows[:6]:
    print('#%s seq%s' % (qid,seq))
    print('  前:',re.sub(r'\s+',' ',s)[:130])
    print('  后:',re.sub(r'\s+',' ',dec(s,MT_EXTRA))[:130])
