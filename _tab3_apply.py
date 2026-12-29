# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db

def fixhead(st):
    lines=st.split('\n')
    for i,ln in enumerate(lines):
        if ln.count('|')>=2:
            head=ln.split('|',1)[0]
            m=re.match(u'^(.*[（）()])\\s*(.+)$', head.strip())
            if m and len(m.group(1).strip())>=8:
                lines[i]=m.group(2).strip()+' |'+ln.split('|',1)[1]
                lines.insert(i, m.group(1).strip())
            break
    return '\n'.join(lines)

ids=[1076282,1261581,1721374,1778954,2112127]
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _tab3_bak as select * from questions where 0')
    c.execute('delete from _tab3_bak')
    led=[]
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=fixhead(st)
        if new==st:
            print('!!! 未变',qid); continue
        c.execute('insert into _tab3_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        led.append((qid,new))
        print('#'+str(qid),'->', [l for l in new.split('\n') if l.count('|')>=2][:1])
    c.commit()
    print('改动',len(led),'备份',c.execute('select count(*) from _tab3_bak').fetchone()[0])
out=r'E:\jin\netclass\data\export\表格表头再拆_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','修复后题干'])
    for qid,new in led: w.writerow([qid,new.replace('\n','⏎')])
