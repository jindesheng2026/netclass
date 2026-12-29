# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0,r"E:\jin\netclass")
import qclean
cases=["考点：二次函数概念.选A.","考点：二次函数的图象特点，顶点坐标.","下列关系式中，属于二次函数的是()","已知：如图，二次函数y=ax²+bx+c…"]
for c in cases:
    print(qclean.is_relic(c), "|", c[:24])
