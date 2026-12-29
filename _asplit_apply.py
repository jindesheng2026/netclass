# -*- coding: utf-8 -*-
import sys, re, os, json, shutil, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
csv.field_size_limit(1<<30)
MD=r'E:\jin\netclass\data\media'
A=re.compile(u'【答案】'); P=re.compile(u'【解析】|【详解】|【解答】')
IMG=re.compile(u'(p\\d+_[0-9A-Za-z_\\-]+\\.(?:png|jpe?g|wmf|emf|gif|bmp))', re.I)
EXTS=('.png','.jpeg','.jpg','.wmf','.emf','.gif','.bmp')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    c.execute('create table if not exists _asplit_bak as select * from questions where 0')
    c.execute('delete from _asplit_bak')
    led=[]; n=0; ncopy=0; shown=0
    for qid,ans,anl,rid,imgs in c.execute("select id,answer,analysis,resource_id,images from questions where pickable=1"):
        if not ans: continue
        ma=A.search(ans); mp=P.search(ans)
        if not (ma and mp and ma.start()<mp.start()): continue
        if (anl or '').strip(): continue
        na=ans[ma.end():mp.start()].strip(); np_=ans[mp.start():].strip()
        if not na: continue
        # 跨卷图复制
        got=[]
        for fn in set(IMG.findall(na)+IMG.findall(np_)):
            mo=re.match(u'p(\\d+)_',fn)
            if not mo or mo.group(1)==str(rid): continue
            src=os.path.join(MD,mo.group(1)); base=os.path.splitext(fn)[0]
            for e in EXTS:
                sp=os.path.join(src,base+e)
                if not os.path.exists(sp): continue
                tp=os.path.join(MD,str(rid),base+e)
                if not os.path.exists(tp):
                    try: shutil.copy2(sp,tp); ncopy+=1
                    except Exception: pass
                got.append(base+e)
                break
        ilist=json.loads(imgs or '[]')
        for fn in got:
            if fn not in ilist: ilist.append(fn)
        if shown<4:
            print('#%d 答案[%d] 解析[%d] 复制图%d'%(qid,len(na),len(np_),len(got)))
            print('   ans:',na[:60].replace(chr(10),'~'))
            shown+=1
        c.execute('insert into _asplit_bak select * from questions where id=?',[qid])
        c.execute('update questions set answer=?,analysis=?,images=? where id=?',[na,np_,json.dumps(ilist,ensure_ascii=False),qid])
        led.append([qid,rid,len(ans),len(na),len(np_),len(got),','.join(got[:4])])
        n+=1
    c.commit()
    print('落库',n,'题 | 复制图文件',ncopy,'个')
    with open(r'E:\jin\netclass\data\export\答案解析切分_20261214.csv','w',newline='',encoding='utf-8-sig') as f:
        wr=csv.writer(f); wr.writerow(['题号','卷ID','原答案长度','新答案长度','解析长度','复制图数','图样本']); wr.writerows(led)
    print('台账已写')
