# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections, hashlib
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True)
EX={1203066,1202862,1048129,143400,807060}
g={x[0] for x in db.execute("SELECT qid FROM golden_truth")}
A={x[0] for x in db.execute("SELECT question_id FROM answers")}
m={x[0] for x in db.execute("SELECT qid FROM manual_block")}
rows=db.execute("""SELECT id,resource_id,stem,options,answer,analysis,has_answer,images,qtype FROM questions WHERE txt_reason=? ORDER BY id""",('统一质检 S06：同卷长答案塌缩',)).fetchall()
def norm(s): return ''.join((s or '').split())
grp=collections.defaultdict(list)
for r in rows: grp[hashlib.md5((norm(r[2])+'||'+norm(r[4])).encode()).hexdigest()].append(r[0])
dups={v[0] for v in grp.values() if len(v)>1}
def classify(r):
    q,rid,stem,opts,ans,ana,ha,imgs,qt=r
    av=(ans or '').strip(); n=len(av)
    if q in g or q in A or q in m or q in EX: return 'MANUAL_护栏跳过'
    if q in dups: return 'DUP_重复劣版'
    if re.match(r'^(一|二|三|四|五|六|七|八|九|十)[、．.．]',av) or re.match(r'^\d+[．.、].*\n\s*\d+[．.、]',av): return 'BLOCK_整卷答案串入'
    if re.fullmatch(r'[（(]?\d?[）)][^。\n]*(见解析|见详解|略|同上|见答案)',av) or ('见解析' in av and n<20): return 'SEEGO_见解析占位'
    if any(k in av for k in ['高分亮点','范文']) or (qt=='solve' and re.search(r'[A-Za-z]{4,}\s+[A-Za-z]{4,}',av) and n>150): return 'ESSAY_作文范文'
    if n<=13: return 'FRAG_短答案碎片'
    # LONG 细判
    ns=norm(stem); na=norm(av)
    head=norm(stem)[:18]
    if head and head in na: return 'LONG_复述题干'
    if re.search(r'(如图，在|如图，已知|如图，平原|已知数轴上|一个圆柱形|小伟|存钱|周存)',av) and not re.search(r'(如图，在|如图，已知|已知数轴上|一个圆柱形|小伟|存钱|周存)',stem or ''):
        return 'LONG_疑似串题'
    return 'LONG_在位候选'
cat=collections.Counter(); out=[]
for r in rows:
    c=classify(r)
    cat[c]+=1
    out.append(dict(qid=r[0],rid=r[1],qt=r[8],ha=r[6],ans_len=len((r[4] or '').strip()),cat=c,stem=(r[2] or '')[:45].replace('\n','|'),ans=(r[4] or '')[:45].replace('\n','|')))
print(cat,"合计",len(out))
with open(r'E:\jin\netclass\scratch\D25\D25_分层.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['qid','rid','qt','ha','ans_len','cat','stem','ans']); w.writeheader(); w.writerows(out)
db.close()
