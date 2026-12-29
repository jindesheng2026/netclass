# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
CAND=u'。．？：:？'
def split_head(head):
    for i in range(len(head)-1, 0, -1):
        if head[i] in CAND:
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right and not left.endswith(u'】'): return left,right
    for i in range(len(head)-1, 0, -1):
        if head[i] in u'）)':
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right and not left.endswith(u'】'): return left,right
    return None

def apply_head(st):
    lines=st.split('\n')
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            head=ln.split('|',1)[0]
            r=split_head(head.strip())
            if r:
                lines[i]=r[1]+' |'+ln.split('|',1)[1]
                lines.insert(i,r[0])
            break
    return '\n'.join(lines)

ids=[2168695,1043466,1074504,1092431,1103088,1103157,1103283,1134079,1138802,1138824,1138825,1260262,1264901,1264923,1281769,1281790]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tab5_bak as select * from questions where 0')
    c.execute('delete from _tab5_bak')
    n=0
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=apply_head(st)
        if new==st: print('未变',qid); continue
        c.execute('insert into _tab5_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        n+=1
    c.commit()
    print('表头再拆:',n,'备份',c.execute('select count(*) from _tab5_bak').fetchone()[0])
    for qid in (1101464,1629518,1643473):
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        print('#'+str(qid),repr(st[:300]))
        print()
