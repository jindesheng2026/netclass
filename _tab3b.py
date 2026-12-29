# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
def fixhead(st):
    lines=st.split('\n')
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            head=ln.split('|',1)[0].strip()
            m=re.match(u'^(.*[）)])\\s*([^）)\\s].*)$', head)
            if m and len(m.group(1).strip())>=8:
                lines[i]=m.group(2).strip()+' |'+ln.split('|',1)[1]
                lines.insert(i, m.group(1).strip())
            break
    return '\n'.join(lines)
ids=[1076282,1261581]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in ids:
        old=c.execute("select stem from _tab3_bak where id=?",[qid]).fetchone()[0]
        new=fixhead(old)
        c.execute('update _tab3_bak set stem=? where id=?',[new,qid])   # 备份表同步存“修好后”
        c.execute('update questions set stem=? where id=?',[new,qid])
        head=[l for l in new.split('\n') if l.count('|')>=2][0]
        print('#'+str(qid),'->',head[:80])
    c.commit()
