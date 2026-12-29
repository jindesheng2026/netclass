# -*- coding: utf-8 -*-
import sys, re, csv
sys.path.insert(0,r'E:\jin\netclass')
import db
KNOWN=re.compile(u'(光在真空|真空中|标准大气压|常温|已知[^。]{0,20}(速度|密度|重力|常量)|空气中|水的密度|水的比热|g[＝=]10)')
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    rows=c.execute('select b.id,b.stem,q.stem,b.answer from _leak_bak b join questions q on q.id=b.id').fetchall()
    sus=[]
    for qid,old,new,an in rows:
        # 找 old 中 replace 掉的部分：old 与 new 逐字对齐，找差异段
        # 简化：new 里是 ______，old 对应位置即被删
        i=0; k=new.find('______')
        while k>=0 and i<len(old):
            # 计算 old 中第 k 个字符对应? 用比例不准，改：去空白后对齐
            i=k+6; k=new.find('______', i)
        # 直接找：old 去掉所有 ______ 对应位置 —— 用 ans 值定位
        p=old.find(new[:0]) 
        # 用删除片段 = old 中在 ______ 处的内容：通过前后文匹配
        pre=new[max(0,new.find('______')-20):new.find('______')]
        j=old.find(pre)
        if j<0: continue
        h=old[j:j+len(pre)+40]
        if KNOWN.search(h): sus.append((qid,h.replace('\n',' ')))
    print('第一轮疑似误伤',len(sus))
    for s in sus[:25]: print('  ',s[0],s[1])
