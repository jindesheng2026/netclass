# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, csv, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
rows=db.execute("""SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer,images FROM questions WHERE txt_reason=? ORDER BY id""",('统一质检 S06：同卷长答案塌缩',)).fetchall()
def parse_opt(o):
    try:
        v=json.loads(o); return v if isinstance(v,list) else []
    except Exception: return []
def classify(ans,ana,stem,qtype):
    a=(ans or '').strip(); n=len(a)
    # 整卷大题头串入：答案以大题标题/多个编号开头
    if re.match(r'^(一|二|三|四|五|六|七|八|九|十)[、．.．]',a) or re.match(r'^\d+[．.、]\s*\S+.*\n\s*\d+[．.、]',a):
        return 'BLOCK_整卷答案串入'
    # 见解析占位
    if re.fullmatch(r'[（(]?\d?[）)][^。\n]*(见解析|见详解|略|同上|见答案)',a) or all(x in a for x in ['见解析']) and n<20:
        return 'SEEGO_见解析占位'
    # 作文范文/亮点
    if any(k in a for k in ['高分亮点','范文','作文']) or (qtype=='solve' and re.search(r'[A-Za-z]{4,}\s+[A-Za-z]{4,}',a) and n>150):
        return 'ESSAY_作文范文'
    if n<=13:
        return 'SHORT_短答案碎片'
    return 'LONG_长答案在位'
cat=collections.Counter(); out=[]
for r in rows:
    q,rid,qt,stem,opts,ans,ana,ha,imgs=r
    c=classify(ans,ana,stem,qt)
    cat[c]+=1
    out.append(dict(qid=q,rid=rid,qt=qt,ha=ha,ans_len=len((ans or '').strip()),cat=c,stem=(stem or '')[:50].replace('\n','|'),ans=(ans or '')[:50].replace('\n','|')))
print(cat,"合计",len(out))
os.makedirs(r'E:\jin\netclass\scratch\D25',exist_ok=True)
with open(r'E:\jin\netclass\scratch\D25\D25_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qt','ha','ans_len','cat','stem','ans']); w.writeheader(); w.writerows(out)
db.close()
