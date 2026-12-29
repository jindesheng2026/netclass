import docx, glob, os
f=sorted(glob.glob(r'E:\jin\netclass\data\export\八年级上册_北师大_·_第1章_勾股定理_·_单元卷A_学生版_*.docx'), key=os.path.getmtime)[-1]
d=docx.Document(f)
for i,p in enumerate(d.paragraphs[:14]):
    print('%02d| %s' % (i, p.text[:150].replace('\n','⏎')))
