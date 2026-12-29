# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
CLOSE=re.compile(u'故选|故答案为|故填|答案[为是]')
TAILCH=u'。．.：: 　'
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    led=[]; shown=0
    for qid,anl in c.execute("select id,analysis from _anl2_bak"):
        cut=None; kind=None
        for k in ('分析','解答','解析','详解'):
            tag=u'【%s】'%k
            if anl.count(tag)<2: continue
            pos=[m.start() for m in re.finditer(re.escape(tag),anl)]
            hits=list(CLOSE.finditer(anl, pos[0], pos[1]))
            if hits:
                cut=hits[-1].end(); kind=k
                # 往后吞：一个选项字母、标点、空格
                for _ in range(4):
                    if cut<pos[1] and (anl[cut] in TAILCH or anl[cut] in u'ABCD'):
                        cut+=1
                    else: break
            break
        if not cut: continue
        new=anl[:cut].strip()
        if shown<6:
            print('#%d %s 保留末55: %s'%(qid,kind,new[-55:].replace(chr(10),'~')))
            print('     丢弃头45: %s'%anl[cut:cut+45].replace(chr(10),'~'))
            shown+=1
        c.execute('update questions set analysis=? where id=?',[new,qid])
        led.append([qid,kind,len(anl),len(new)])
    c.commit()
    print('重截',len(led),'题')
    with open(r'E:\jin\netclass\data\export\解析吞下一题_截断_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','标记','原长','新长']); wr.writerows(led)
