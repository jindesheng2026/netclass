# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
CLOSE=re.compile(u'故选\\s*[：:]?\\s*[A-D]?|故答案为|故填|答案[为是]')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    led=[]; shown=0
    for qid,anl in c.execute("select id,analysis from _anl2_bak"):
        # 用备份里的原值重算
        cut=None; kind=None
        for k in ('分析','解答','解析','详解'):
            tag=u'【%s】'%k
            if anl.count(tag)<2: continue
            pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
            seg=anl[pos[0]:pos[1]]
            hits=list(CLOSE.finditer(seg))
            if hits:
                cut=pos[0]+hits[-1].end(); kind=k
            break
        if not cut: continue
        new=anl[:cut].strip()
        if shown<5:
            print('#%d %s 保留末50: %s'%(qid,kind,new[-50:].replace(chr(10),'~')))
            print('     丢弃头50: %s'%anl[cut:cut+50].replace(chr(10),'~'))
            shown+=1
        c.execute('update questions set analysis=? where id=?',[new,qid])
        led.append([qid,kind,len(anl),len(new)])
    c.commit()
    print('重截',len(led),'题')
    with open(r'E:\jin\netclass\data\export\解析吞下一题_截断_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','标记','原长','新长']); wr.writerows(led)
    print('台账已更新')
