# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db

def refit(st):
    lines = st.split('\n')
    for i, ln in enumerate(lines):
        if ln.count('|') >= 2:
            head = ln.split('|', 1)[0]
            pos = max([head.rfind(ch) for ch in u'。．？：'])
            if pos > 0 and pos < len(head) - 1:
                left = head[:pos+1].rstrip()
                right = head[pos+1:].strip()
                if len(left) >= 8 and right:
                    lines[i] = right + ' |' + ln.split('|', 1)[1]
                    lines.insert(i, left)
            break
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
    c.execute('create table if not exists _tab2_bak as select * from questions where 0')
    c.execute('delete from _tab2_bak')
    done=[]
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=refit(st)
        if new==st: continue
        c.execute('insert into _tab2_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        done.append((qid,new))
    c.commit()
    print('改动:',len(done),' 备份行数:',c.execute('select count(*) from _tab2_bak').fetchone()[0])
    # 复核：还剩表头首格过长/带句号的
    left=[]
    for qid,st in done:
        for ln in st.split('\n'):
            if ln.count('|')>=2:
                h=ln.split('|',1)[0].strip()
                if len(h)>14 or re.search(u'[。．？：]',h): left.append((qid,h[:70]))
                break
    print('仍不合格的表头:',len(left))
    for x in left[:10]: print('  ',x[0],'|',x[1])

out=r'E:\jin\netclass\data\export\表格二次拆分_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','修复后题干'])
    for qid,new in done: w.writerow([qid,new.replace('\n','⏎')])
print('台账',out)
