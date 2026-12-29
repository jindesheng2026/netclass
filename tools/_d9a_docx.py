import zipfile, re, sys, os, collections
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\资料库\01 教学资源\初中数学压轴题\初一压轴题汇总.docx'
print('存在:', os.path.exists(p), '大小 %.1fMB' % (os.path.getsize(p)/1048576 if os.path.exists(p) else 0))
z = zipfile.ZipFile(p)
names = z.namelist()
print('条目数', len(names))
for pat in ('word/embeddings/', 'word/media/', 'word/'):
    c = collections.Counter(os.path.splitext(n)[1].lower() for n in names if n.startswith(pat))
    print(pat, '->', sorted(c.items())[:8], '共', sum(1 for n in names if n.startswith(pat)))
doc = z.read('word/document.xml').decode('utf-8', 'ignore')
for tag in ('<m:oMath', '<m:oMathPara', 'oleObject', '<w:object', 'w:drawing', 'v:imagedata'):
    print('  %-14s %d' % (tag, doc.count(tag)))
emb = [n for n in names if n.startswith('word/embeddings/') and n.lower().endswith('.bin')]
print('embeddings bin:', len(emb), emb[:4])
if emb:
    b = z.read(emb[0])
    print('  首个 bin 大小', len(b), ' 头部字节', b[:120])
    print('  含 Equation Native:', b'Equation Native' in b)
    i = b.find(b'Equation Native')
    if i > 0:
        seg = b[i:i+400]
        print('  MTEF 片段:', seg[:200])
