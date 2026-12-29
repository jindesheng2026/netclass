# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

re_banner=re.compile(r'题型[一二三四五六七八九十]|专题\s*\d|共\s*\d+\s*小题|第\s*\d+\s*讲|^\s*20\d\d\s')
re_ask=re.compile(r'填[“"\s]*[＞＜＝=][”"\s、，或]|[＞＜＝=][”"\s]*、[”"\s]*[＝=＜＞][”"\s]*或[”"\s]*[＞＜＝=]')
re_cmp=re.compile(r'[A-Za-z0-9\)）]\s*[＞＜＝=]\s*[0-9A-Za-z]')
re_ana=re.compile(r'【分析】|【解答】|解：|故答案为|∵|∴|分析：|解答：')
re_wrap=re.compile(r'[A-Za-z]\n[=xX0-9]')
re_tail=re.compile(r'(故选|答案：|解析：|【解析】)\s*[A-Za-z＜＞＜＝=0-9]?\s*$')

buckets={k:[] for k in ['A_ans_is_ana','B_stem_banner','C_filled_cmp','D_opt_bad','E_ana_frag','G_wrap','H_ans_empty','I_tail_nextq']}
n=0
for q in db.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,images,pickable FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    n+=1
    stem=q['stem'] or ''; ans=q['answer'] or ''; ana=q['analysis'] or ''; opts=q['options'] or ''
    if re_ana.search(ans) or len(ans.strip())>=40: buckets['A_ans_is_ana'].append(qid)
    if re_banner.search(stem): buckets['B_stem_banner'].append(qid)
    if re_ask.search(stem) and re_cmp.search(stem): buckets['C_filled_cmp'].append(qid)
    # options
    bad=False; ol=[]
    try:
        ol=json.loads(opts) if opts.strip() else []
        if not isinstance(ol,list): bad=True
        elif len(ol)==0: bad=True
        else:
            for e in ol:
                if not str(e).strip(): bad=True
                if len(str(e))>60: bad=True
    except Exception:
        bad=True
    if bad: buckets['D_opt_bad'].append(qid)
    if len(re.sub(r'\s','',ana))<10: buckets['E_ana_frag'].append(qid)
    if re_wrap.search(stem) or re_wrap.search(ana): buckets['G_wrap'].append(qid)
    if not ans.strip(): buckets['H_ans_empty'].append(qid)
    if re_tail.search(stem): buckets['I_tail_nextq'].append(qid)

print('在池非护栏',n)
for k,v in buckets.items():
    print('%-16s %d'%(k,len(v)))
db.close()
