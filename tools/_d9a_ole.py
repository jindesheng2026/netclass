import zipfile, re, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\资料库\01 教学资源\初中数学压轴题\初一压轴题汇总.docx'
z = zipfile.ZipFile(p)
for name in ('word/embeddings/oleObject1.bin', 'word/embeddings/oleObject2.bin', 'word/embeddings/oleObject3.bin'):
    b = z.read(name)
    s16 = b.decode('utf-16-le', 'ignore')
    names = re.findall(r'[A-Za-z0-9_. \-\x00]{4,40}', s16)
    cand = [x.replace('\x00', '').strip() for x in names if len(x.replace('\x00', '').strip()) >= 4]
    print(name, 'len', len(b))
    print('  UTF16 名候选:', cand[:8])
    asc = re.findall(rb'[ -~]{4,40}', b)
    print('  ASCII 候选:', [x.decode() for x in asc][:10])
    print('  含 MTEF 特征(0x03 0x08 / Equation):', b'Equation' in b, b'MathType' in b)
