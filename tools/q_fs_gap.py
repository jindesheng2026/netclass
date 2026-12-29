# -*- coding: utf-8 -*-
"""对比文件系统与库：找出 初中整理266 下 未入库 的 数理化 文档"""
import os, sys, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db
db.connect()
SRC = r'E:\BaiduNetdiskDownload\初中整理266'
DOC = ('.doc', '.docx', '.pdf')
in_db = set()
for r in db.qall("select path from resources where path like 'E:\\BaiduNetdiskDownload\\初中整理266%'"):
    in_db.add(os.path.normcase(r['path'] if isinstance(r, dict) else r[0]))
print('库内该路径资源:', len(in_db))
fs = []
for root, dirs, files in os.walk(SRC):
    for f in files:
        if f.lower().endswith(DOC):
            fs.append(os.path.join(root, f))
print('文件系统文档:', len(fs))
miss = [p for p in fs if os.path.normcase(p) not in in_db]
print('未入库文档:', len(miss))
LI = ('数学', '物理', '化学')
cnt = {}
for p in miss:
    rel = p[len(SRC):]
    hit = [s for s in LI if s in rel]
    key = hit[0] if hit else '其他/未标科目'
    cnt[key] = cnt.get(key, 0) + 1
print('未入库按科目线索:', cnt)
open(os.path.join(ROOT, 'data', '未入库_初中266.txt'), 'w', encoding='utf-8').write('\n'.join(miss))
print('清单 -> data/未入库_初中266.txt')
for p in miss[:15]:
    print('  ', p[len(SRC):][:110])
