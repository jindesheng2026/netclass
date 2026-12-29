# -*- coding: utf-8 -*-
import fitz, re
def scan(path, kws, label):
    doc=fitz.open(path)
    print('########',label,'pages',len(doc))
    for i,page in enumerate(doc):
        t=page.get_text()
        if any(k in t for k in kws):
            for k in kws:
                if k in t:
                    idx=t.find(k)
                    print(f'--- p{i} kw={k} ---')
                    print(t[max(0,idx-150):idx+350])
                    break
    doc.close()
scan(r'D:\资料库\01 教学资源\高中\高一\物理\统考真题\期末\2022-2023学年深圳市龙华区高一(上)期末物理试卷及答案.pdf',
     ['比亚迪','加速性能','v＝6t','6t'], '57239 物理 v=6t')
scan(r'D:\资料库\01 教学资源\初中\九年级\数学\模拟卷\【2月 27校联考】2022年初三质量检测  数学试卷+解析答案.pdf',
     ['红桃','剪刀','频率估计概率','0.33','0.365'], '17674 频率0.33')
