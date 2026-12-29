# -*- coding: utf-8 -*-
"""D39 错挂题: 解析版切块匹配定位, 只读预览, 不写库。"""
import os, sys, sqlite3, re, json, fitz
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
WRONG=[1851312,1851319,1851311,1851313,1851314,1851316,
 1857021,1860381,1901125,1901128,1946993,1947138,1947139,1961193,
 1858333,1879452,1881683,1881902,1914481,1946858,1946895,1947090,
 1950379,1950388,1951844,1952840,1960524,1960658,1964791,2228508]

def cn_feats(s):
    s=re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]','',s or '')
    # 连续中文片段
    return [x for x in re.findall(r'[\u4e00-\u9fa5]{3,}',s) if x not in ('下列','如图','正确的是','不正确的是','错误的是','说法正确','说法错误','正确的是下列')]

def split_blocks(text):
    # 按 题号． 切块
    parts=re.split(r'(?m)^\s*(\d{1,2})[．.]\s*', text)
    blocks={}
    # parts[0]=前置, 之后成对 num, body
    for i in range(1,len(parts)-1,2):
        num=parts[i]; body=parts[i+1]
        blocks.setdefault(num,[]).append(body.strip())
    return blocks

con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for qid in WRONG:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    r=con.execute('SELECT path FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
    if not r or not os.path.exists(r['path']):
        print('#%s rid%s 源缺失'%(qid,q['resource_id'])); continue
    doc=fitz.open(r['path']); full=''
    for p in doc: full+=p.get_text()+'\n'
    doc.close()
    opts=json.loads(q['options']) if q['options'] else []
    feats=cn_feats(q['stem'])
    # 选项指纹: 去符号后碎片
    opt_frag=[re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]','',o) for o in opts]
    # 题干行匹配: 逐行找含任一特征词
    lines=full.splitlines()
    best=None
    for ln in lines:
        ln2=re.sub(r'\s+','',ln)
        hit=[f for f in feats if f and f in ln2]
        if hit:
            # 选项指纹
            of=[x for x in opt_frag if x and len(x)>=2 and x in re.sub(r'\s+','',full)]
            best=(ln2[:46],hit,of)
            break
    ans=re.search(r'【答案】\s*([A-D])',full)
    print('#%s rid%s ans库=%s | 特征=%s'%(qid,q['resource_id'],repr(q['answer']),feats[:3]))
    print('   定位:',best[0] if best else '未命中', '| 命中词',best[1] if best else '')
con.close()
