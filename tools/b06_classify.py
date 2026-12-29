# -*- coding: utf-8 -*-
"""
B06 乱码族（GREEK/FFFD）分类扫描（只读，不写库）。
输入：data/export/_r105_B06分型_20261216.csv（id,rid,seq,qtype,乱码族）
输出：data/export/_b06_定性台账_<date>.csv，分桶：
  符号占位留档 / 候选-缺一式(回源看图) / 候选-无解析(回源补解析) / 候选-短碎片(人工复核) /
  候选-破碎串题(人工) / 池外保护不动 / 缺失(台账残留)
判据见 解析规则.md §192。文本正则不可靠区分配图承载条件/括号交叉误报/真缺式，候选须回源看图人工复核。
用法：python tools/b06_classify.py
"""
import csv, os, re, sqlite3, datetime, sys, io
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB=os.path.join(ROOT,'data','app.db'); EXP=os.path.join(ROOT,'data','export')
SRC=os.path.join(EXP,'_r105_B06分型_20261216.csv')
UP=set('íìï'); DN='î'; EQ=re.compile(r'[0-9a-zA-Z=<>≤≥≠]')
def missing_brace(stem):
    pos=[(i,ch) for i,ch in enumerate(stem) if ch in UP or ch==DN]
    miss=0
    for k,(i,ch) in enumerate(pos):
        if ch in UP:
            j=next((p for p in pos[k+1:] if p[1]==DN),None)
            if j and not EQ.search(stem[i+1:j[0]]): miss+=1
    return miss
con=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True,timeout=120); con.row_factory=sqlite3.Row
ts=datetime.date.today().strftime('%Y%m%d')
out=os.path.join(EXP,f'_b06_greek粗分_{ts}.csv')
rows=list(csv.DictReader(open(SRC,encoding='utf-8-sig')))
w=csv.writer(open(out,'w',encoding='utf-8-sig',newline=''))
w.writerow(['题目id','资源id','乱码族','定性','在池','题干长','答案长','解析长','题干摘要'])
C={}
for r in rows:
    qid=int(r['id']); q=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: tag='缺失(台账残留)'
    elif q['pickable']!=1: tag='池外保护不动'
    else:
        stem=q['stem'] or ''; anl=q['analysis'] or ''
        if not anl.strip(): tag='候选-无解析(回源补解析)'
        elif len(stem)<30: tag='候选-短碎片(人工复核)'
        elif missing_brace(stem)>0: tag='候选-缺一式(回源看图)'
        else: tag='符号占位留档'
    C[tag]=C.get(tag,0)+1
    if q:
        w.writerow([qid,q['resource_id'],r['乱码族'],tag,'Y' if q['pickable']==1 else 'N',
            len(q['stem'] or ''),len((q['answer'] or '').strip()),len(q['analysis'] or ''),
            (q['stem'] or '')[:48].replace('\n',' ')])
con.close()
print(out)
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(' ',k,v)
