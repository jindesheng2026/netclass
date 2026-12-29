import sys; sys.path.insert(0,r'E:\jin\netclass')
sys.argv=['x']
import importlib.util
spec=importlib.util.spec_from_file_location('cs',r'E:\jin\netclass\tools\calc_slicer.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for rid,path,ext in [(33970,r'D:\资料库\01 教学资源\小学\一年级\数学\专项训练\一（上）数学20以内连续加法口算.docx','.docx')]:
    lines=m.extract_lines(path,ext)
    print('lines',len(lines))
    for x in lines[:25]: print(repr(x[:80]))
