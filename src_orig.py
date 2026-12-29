# -*- coding: utf-8 -*-
import fitz
def scan(path,kws,label):
    doc=fitz.open(path); print('####',label,'pages',len(doc))
    for i,page in enumerate(doc):
        t=page.get_text()
        if any(k in t for k in kws):
            for k in kws:
                if k in t:
                    idx=t.find(k); print('--- p',i,k); print(t[max(0,idx-120):idx+300]); break
    doc.close()
scan(r'D:\资料库\01 教学资源\初中\九年级\数学\模拟卷\2022年广东省深圳市宝安区中考数学二模试题（原卷版）.pdf',
     ['-2tx','x²﹣2tx','抛物线','对称点'],'17277 抛物线')
scan(r'D:\资料库\01 教学资源\初中\八年级\数学\统考真题\期中\广东省深圳市宝安区振兴学校2022-2023学年八年级下学期期中考试数学试题（原卷版）.pdf',
     ['不成立','x>y','x ＞ y','不等式'],'27663 不等式')
