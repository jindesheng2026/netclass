# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db

def fix_tail(st):
    lines=st.split('\n')
    for i in range(len(lines)-1,-1,-1):
        if lines[i].count('|')>=2:
            raw=lines[i].split('|')[-1]
            tail=raw.lstrip()
            m=re.match(u'^(\\d+(?:\\.\\d+)?)[ \\u00a0]+(.+)$', tail, re.S)
            if m:
                rest=m.group(2).strip()
                if len(rest)>=6 and re.search(u'[（）()]|^则|^这|^该|^这些|^分别|^求|^若|^表|^据', rest):
                    lines[i]=lines[i][:len(lines[i])-len(tail)]+m.group(1)
                    lines.insert(i+1, rest)
            break
    return '\n'.join(lines)

with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    ids=[r[0] for r in c.execute("select id from _tabjoin_bak").fetchall()]
    c.execute('create table if not exists _tab4_bak as select * from questions where 0')
    c.execute('delete from _tab4_bak')
    done=[]
    for qid in ids:
        st=c.execute("select stem from questions where id=?",[qid]).fetchone()[0]
        new=fix_tail(st)
        if new==st: continue
        c.execute('insert into _tab4_bak select * from questions where id=?',[qid])
        c.execute('update questions set stem=? where id=?',[new,qid])
        done.append((qid,new))
    c.commit()
    print('尾巴拆分:',len(done),'备份',c.execute('select count(*) from _tab4_bak').fetchone()[0])
    for qid,new in done[:8]:
        print(' #'+str(qid),'尾:',[l for l in new.split('\n') if l.count('|')>=2][-1][-60:])
out=r'E:\jin\netclass\data\export\表格尾巴拆分_20261214.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','修复后题干'])
    for qid,new in done: w.writerow([qid,new.replace('\n','⏎')])
print(out)
