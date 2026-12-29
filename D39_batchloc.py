# -*- coding: utf-8 -*-
"""D39 批量定位: 解析版切块, 题干+选项指纹匹配, 输出 top1 候选。只读。"""
import os, sys, sqlite3, re, json, fitz, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
REST=[1851312,1851319,1851311,1851313,1851314,1851316,
 1857021,1860381,1901125,1901128,1946993,1947138,1947139,1961193,
 1858333,1879452,1881683,1881902,1914481,1946858,1946895,1947090,
 1950379,1950388,1951844,1952840,1964791,2228508]
STOP=set('下列 如图 正确 错误 说法 变形 方程 等式 关于 已知 若 一个 我们 这个 以下 其中 成立 条件 个数 命题 现象 位置 平移 不等式 方程组 抛物线 三角形 直线 坐标 单位 长度 式子 描述 生活 老师 同学'.split())
def toks(s):
    s=re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]','',s or '')
    return [t for t in re.findall(r'[\u4e00-\u9fa5]{2,}|[A-Za-z]',s) if t not in STOP]
def blocks(doc):
    full=''
    for p in doc: full+=p.get_text()+'\n'
    parts=re.split(r'(?m)^\s*(\d{1,2})[．.]\s*',full)
    bs=[]
    for i in range(1,len(parts)-1,2):
        body=parts[i+1]
        am=re.search(r'【答案】\s*([A-D]|[^\s【]{1,12})',body)
        bs.append((parts[i],body.strip(),am.group(1) if am else ''))
    return full,bs
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
out=[]
for qid in REST:
    q=con.execute('SELECT * FROM questions WHERE id=?',(qid,)).fetchone()
    if not q: continue
    r=con.execute('SELECT path FROM resources WHERE id=?',(q['resource_id'],)).fetchone()
    if not r or not os.path.exists(r['path']):
        out.append(dict(qid=qid,rid=q['resource_id'],status='源缺失')); continue
    doc=fitz.open(r['path']); full,bs=blocks(doc); doc.close()
    opts=json.loads(q['options']) if q['options'] else []
    otoks=[re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]','',o) for o in opts]
    qt=toks(q['stem'])
    best=None;bestscore=-1
    for num,body,ans in bs:
        head=' '.join(body.splitlines()[:2])
        bt=toks(body)
        hit=len([t for t in qt if t in body])
        opt_hit=len([o for o in otoks if len(o)>=2 and o in body])
        score=hit*2+opt_hit
        if score>bestscore:
            bestscore=score;best=(num,body[:80].replace('\n',' '),ans,hit,opt_hit)
    out.append(dict(qid=qid,rid=q['resource_id'],ans_lib=(q['answer'] or '')[:8],
        cand=best[0] if best else '',ans_src=best[2] if best else '',
        hit=best[3] if best else 0,opth=best[4] if best else 0,
        head=(best[1] if best else '')[:50]))
for o in out:
    print('#%s rid%s 库答=%s 候选题号%s 源答=%s 词命中%s 选项命中%s | %s'%(
        o['qid'],o['rid'],o['ans_lib'],o['cand'],o['ans_src'],o['hit'],o['opth'],o['head']))
with open(os.path.join(ROOT,'scratch','D39','D39_mm_loc.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
con.close()
