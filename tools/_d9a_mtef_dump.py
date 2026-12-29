import zipfile, io, sys
sys.stdout.reconfigure(encoding='utf-8')
import olefile
p = r'D:\资料库\01 教学资源\初中数学压轴题\初一压轴题汇总.docx'
z = zipfile.ZipFile(p)
for name in ('word/embeddings/oleObject1.bin', 'word/embeddings/oleObject2.bin', 'word/embeddings/oleObject6.bin'):
    b = z.read(name)
    ole = olefile.OleFileIO(io.BytesIO(b))
    print('===', name, 'streams:', ole.listdir())
    for s in ole.listdir():
        if s[-1].startswith('Equation'):
            data = ole.openstream(s).read()
            print('  stream', s, 'len', len(data))
            print('  hex:', data[:80].hex(' '))
            print('  head:', list(data[:8]))
