# -*- coding: utf-8 -*-
import os,sys,hashlib,csv,sqlite3
ROOT=r'E:\jin\netclass'; os.chdir(ROOT); sys.path.insert(0,ROOT)
CSV=r'E:\jin\netclass\data\export\_d508w_曹老师_md5命中.csv'
ref={}
with open(CSV,encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        ref[(r['rid'],r['file'])]=(r['cluster'],r['md5'],r['bytes'])
samples=[('27540','p27540_p19_3.png'),('27540','p27540_p19_2.png'),
('742657','p742657_p11_3.png'),('742657','p742657_p11_2.png'),
('27543','p27543_p7_2.png'),('27543','p27543_p7_1.png'),
('742677','p742677_p8_1.png'),('26996','p26996_p10_5.png')]
for rid,fn in samples:
    p=os.path.join(ROOT,'data','media',rid,fn)
    if not os.path.exists(p): print(rid,fn,'文件已不在磁盘'); continue
    b=open(p,'rb').read(); md5=hashlib.md5(b).hexdigest()
    cl,csvmd5,csvbytes=ref.get((rid,fn),('?','?','?'))
    match='MD5一致' if md5==csvmd5 else 'MD5不符(变体)'
    print(f'{rid}/{fn} 字节{len(b)} CSVmd5={csvmd5} 实算={md5} [{cl}] {match}')
