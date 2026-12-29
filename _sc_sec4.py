# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SEC=re.compile(u'^[一二三四五六七八九十]+、.{0,18}$')
END=re.compile(r'[。？！．.）)\]]$')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    want=[u'三、用所给词的适当形式填空',u'四、单项选择',u'二、拓展提升']
    shown={w:0 for w in want}
    for qid,st in c.execute("select id,stem from questions where pickable=1").fetchall():
        if not st: continue
        ls=[x.strip() for x in st.split('\n') if x.strip()]
        if len(ls)>=2 and SEC.match(ls[-1]) and not re.search(u'题|分|共',ls[-1]) and END.search(ls[-2]) and ls[-1] in want:
            if shown[ls[-1]]<2:
                shown[ls[-1]]+=1
                print('==',qid,'|',ls[-1])
                print('   ',ls[-2][:150])
