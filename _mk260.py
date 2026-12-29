# -*- coding: utf-8 -*-
p=r'E:\jin\netclass\app.py'
s=open(p,encoding='utf-8').read()
s=s.replace(u"# 下标数字（U+2080-2089）：库里存 Unicode，渲染转 <sub>（本机中文字体无这些字形）",
            u"# D260 下标数字（U+2080-2089）：库里存 Unicode 便于搜索，渲染转 <sub>。\n"
            u"# 微软雅黑/宋体/Arial 都没有这些字形，桌面靠浏览器回退字体拼出来，手机端可能出方框。")
open(p,'w',encoding='utf-8').write(s)
print('marked')
