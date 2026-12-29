# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db

def refit(st):
    lines = st.split('\n')
    # A 表头前的引导句
    for i, ln in enumerate(lines):
        if ln.count('|') >= 2:
            head = ln.split('|')[0]
            pos = max([head.rfind(ch) for ch in u'。．？：'])
            if pos > 0 and pos < len(head) - 1:
                left = head[:pos+1].rstrip()
                right = head[pos+1:].strip()
                if len(left) >= 8 and right:
                    lines[i] = right + '|' + ln.split('|', 1)[1]
                    lines.insert(i, left)
            break
    # B 末格尾巴
    for i in range(len(lines)-1, -1, -1):
        if lines[i].count('|') >= 2:
            tail = lines[i].split('|')[-1]
            m = re.match(u'^(\\d+(?:\\.\\d+)?)[ \\u00a0]+', tail)
            if m:
                rest = tail[m.end():].strip()
                if len(rest) >= 6 and re.search(u'[（）()]|^则|^这|^该|^这些|^分别|^求|^若', rest):
                    lines[i] = lines[i][:len(lines[i])-len(tail)] + m.group(1)
                    lines.insert(i+1, rest)
            break
    return '\n'.join(lines)

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    n=0
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=refit(st)
        if new!=st:
            n+=1
            if n<=14:
                a=[l for l in st.split('\n') if l.count('|')>=2]
                b=[l for l in new.split('\n') if l.count('|')>=2]
                print('#'+str(qid))
                print('  OLD头:', (a[0][:90] if a else '').replace('\n',''))
                print('  NEW头:', (b[0][:90] if b else ''))
                pre = new.split('\n')[0] if new.split('\n')[0].count('|')<2 else ''
                print('  前置句:', pre[:70])
                print()
print('会改动的题数:',n,'/',len(ids))
