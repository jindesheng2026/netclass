# -*- coding: utf-8 -*-
import sys, re, os, shutil, json
sys.path.insert(0,r'E:\jin\netclass')
import db
MD=r'E:\jin\netclass\data\media'
A=re.compile(u'【答案】'); P=re.compile(u'【解析】|【详解】|【解答】')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    r=c.execute('select answer,analysis,images,resource_id from questions where id=1262099').fetchone()
    ans,anl,imgs,rid=r
    ma=A.search(ans); mp=P.search(ans)
    new_ans=ans[ma.end():mp.start()].strip()
    new_anl=ans[mp.start():].strip()
    print('=== 新 answer ===');print(repr(new_ans))
    print('=== 新 analysis 前 200 ===');print(new_anl[:200])
    # 图归属：解析里出现别卷图名 → 从别卷目录复制到本卷
    others=set(re.findall(u'(p\\d+_[0-9A-Za-z_\\-]+\\.(?:png|jpe?g|wmf|emf|gif|bmp))', new_anl, re.I))
    moved=[]
    for fn in others:
        orid=re.match(u'p(\\d+)_', fn).group(1)
        if orid==str(rid): continue
        src_dir=os.path.join(MD,orid); dst_dir=os.path.join(MD,str(rid))
        base=os.path.splitext(fn)[0]
        for ext in ('.png','.jpeg','.jpg','.wmf','.emf','.gif','.bmp'):
            sp=os.path.join(src_dir,base+ext)
            if os.path.exists(sp):
                tp=os.path.join(dst_dir,base+ext)
                if not os.path.exists(tp):
                    shutil.copy2(sp,tp); moved.append(base+ext)
    print('复制图',len(moved),'个:',moved[:8])
    # images 字段补上
    ilist=json.loads(imgs or '[]')
    for fn in others:
        if fn not in ilist: ilist.append(fn)
    c.execute('create table if not exists _q1262099_bak as select * from questions where 0')
    c.execute('insert into _q1262099_bak select * from questions where id=1262099')
    c.execute('update questions set answer=?,analysis=?,images=? where id=1262099',[new_ans,new_anl,json.dumps(ilist,ensure_ascii=False)])
    c.commit()
    print('已落库; images 数',len(ilist))
