import sys,re,difflib
sys.stderr=open("nul","w")
import fitz,sqlite3
sys.path.insert(0,"tools")
from page_align_fix import norm,anchor,is_bad,good,align_fix
c=sqlite3.connect(r"E:\jin\netclass\data\app.db",timeout=120);c.text_factory=str
p=c.execute("select path from resources where id=737721").fetchone()[0]
d=fitz.open(p)
pg=norm(d[0].get_text("text"))
s=c.execute("select stem from questions where id=1948365").fetchone()[0]
a=norm(s);key=anchor(s)[:24]
m=difflib.SequenceMatcher(None,key,pg,autojunk=False).find_longest_match(0,len(key),0,len(pg))
print("b=",m.b,"size",m.size)
st=max(0,m.b-10);win=pg[st:m.b+len(a)+40]
print("win=",repr(win[:60]))
b=norm(win)
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
for t,i1,i2,j1,j2 in sm.get_opcodes():
    print(t,repr(a[i1:i2]),"|",repr(b[j1:j2]),"bad_a",is_bad(a[i1:i2]),"good_b",good(b[j1:j2]))
print("RESULT",align_fix(s,win))
