# -*- coding: utf-8 -*-
import zipfile,re
for tag,p in [
 ('743593',r'D:\资料库\04 待归类\新增初中数学试卷\七上数学\北师（数学）\新七上数学期末复习专题（北师大）\专题02 有理数及其运算（易错必刷40题12种题型专项训练）（解析版）.docx'),
 ('744870',r'D:\资料库\03 招生运营\第15讲 暑假预习成果测试卷（第1~4章）（教师版）-新七年级数学暑假讲义（北师大版）.docx')]:
    z=zipfile.ZipFile(p); xml=z.read('word/document.xml').decode('utf-8')
    paras=re.findall(r'<w:p[ >].*?</w:p>',xml,re.S)
    print('####',tag,'drawing=',xml.count('<w:drawing'),'OLEObject=',xml.count('OLEObject'),'pic=',xml.count('pic:pic'))
    # 输出含分式 m:f 的段数
    print('  m:f 分式段=',sum('<m:f>' in x or '<m:f ' in x for x in paras))
