# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import db
SUP=u'⁰¹²³⁴⁵⁶⁷⁸⁹'
RX=re.compile(u'(\\d+\\.?\\d*)\\s*×\\s*10\\s*([0-9]{1,2})(?!\\d)')
ANSUP=re.compile(u'×10[⁰¹²³⁴⁵⁶⁷⁸⁹]')
MAP=dict(zip(SUP,'0123456789'))
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    can=[]; sample=0
    for qid,st,an,anl in c.execute("select id,stem,answer,analysis from questions where pickable=1"):
        if not st or not an: continue
        a1=ANSUP.search(an) or ANSUP.search(anl or '')
        if not a1: continue
        mm=RX.findall(st)
        if not mm: continue
        # 取出答案里出现的上标指数集合
        sup_idx=set()
        src=(an or '')+' '+(anl or '')
        for m in re.finditer(u'×10([⁰¹²³⁴⁵⁶⁷⁸⁹]+)', src):
            sup_idx.add(''.join(MAP.get(ch,ch) for ch in m.group(1)))
        hit=[(b) for a,b in mm if b in sup_idx]
        if hit:
            can.append((qid,st,an,sup_idx,sorted(set(b for a,b in mm)),len(mm)))
            if sample<6:
                i=st.find('×10')
                print('#',qid,'答案上标',sorted(sup_idx),'题干',sorted(set(b for a,b in mm)))
                print('   stem:',st[max(0,i-30):i+35].replace(chr(10),'~'))
                print('   ans :',(an or '')[:70].replace(chr(10),'~'))
                sample+=1
    print()
    print('答案已有上标且与题干指数可对齐的题:',len(can))
