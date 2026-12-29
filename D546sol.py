# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
EX={1203066,1202862,1048129,143400,807060}
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
g=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
an=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))
par=re.compile(r'[（(]([^（）()]{2,80})[)）]')
glue=re.compile(r'=\s*[0-9.\-–﹣+]+(?:[xyzkab][0-9.]*[+\-−﹣]?[xyzkab]?)*\s*[xyzkab]\s*=|=\s*[xyzkab]\s*[xyzkab]\s*=')
sep=re.compile(r'[；;，,、①②③④⑤⑥⑦⑧⑨\n]')
VAR=re.compile(r'[xyzkabcrmn]')
def eq_vars(seg): return [len(VAR.findall(p)) for p in seg.split('=') if p!='']
sol=[]
for q in db.execute("SELECT id,resource_id rid,qtype,analysis,answer,stem FROM questions WHERE pickable=1"):
    if q['id'] in EX or q['id'] in g or q['id'] in an or q['id'] in mb: continue
    blob='\n'.join(x or '' for x in (q['stem'],q['analysis'],q['answer']))
    for seg in par.findall(blob):
        if seg.count('=')<2 or not glue.search(seg) or sep.search(seg): continue
        if '/' in seg and re.fullmatch(r'[^=]*/[^=]*(=[^=]*/[^=]*)+',seg): continue
        nv=eq_vars(seg)
        if nv and all(v==1 for v in nv): sol.append((q['id'],q['rid'],seg))
for s in sol: print(s)
db.close()
