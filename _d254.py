# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import py_compile
py_compile.compile(r'E:\jin\netclass\app.py', doraise=True); print('py_compile OK')
import app
with app.app.test_request_context('/'):
    h=app.render_q('如图，在平面直角坐标系中，菱形ABOC的顶点O在坐标原点，边BO在x轴的负半轴上，∠BOC=60°，顶点C的坐标为（m， 【IMG:p16645_062.png】），反比例函数 【IMG:p16645_063.png】 的图像与菱形对角线AO交于D点，连接BD，当BD⊥x轴时，k的值是（） 【IMG:p16645_064.png】', 16645)
for i in re.findall(r'<img[^>]*>', h): print(i)
