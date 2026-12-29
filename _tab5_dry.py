# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db

CAND=u'。．？：:？'
def split_head(head):
    """从右往左找标点，切出引导句；返回 (left,right) 或 None"""
    best=None
    for i in range(len(head)-1, 0, -1):
        ch=head[i]
        if ch in CAND:
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right:
                return left, right
    # 括号：取最右的 ） 且有后续
    for i in range(len(head)-1, 0, -1):
        if head[i] in u'）)' :
            left=head[:i+1].strip(); right=head[i+1:].strip()
            if len(left)>=8 and right:
                return left, right
    return None

ids=[1643473,2168695,2169382,1043466,1074504,1092431,1101464,1103088,1103157,1103283,1134079,1138802,1138824,1138825,1260262,1264901,1264923,1281769,1281790,1629518]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        head=[l for l in st.split('\n') if l.count('|')>=2]
        if not head: print('#'+str(qid),'无表格行'); continue
        h=head[0].split('|',1)[0].strip()
        r=split_head(h)
        print('#'+str(qid), '| head=',h[:60], ' => ', (r[0][:30]+' || '+r[1][:30]) if r else 'NO')
