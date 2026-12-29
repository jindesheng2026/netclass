# -*- coding: utf-8 -*-
"""D35 题干尾部模块/题型标题残尾 + 水印页眉剥离。用法: python D35_apply.py [--apply]"""
import sqlite3, os, sys, re, json, datetime
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
APPLY='--apply' in sys.argv
EX={1203066,1202862,1048129,143400,807060}

re_head=re.compile(r'[ \t]*[一二三四五六七八九十百]+、[^\n（）()]{2,22}（共\s*\d+\s*小题[^）]*）')
re_ttype=re.compile(r'[ \t]*（题型[一二三四五六七八九十]+）')
re_mod=re.compile(r'[ \t]*(页\s*基础过关练|题型[一二三四五六七八九十][:：、．. ]?[^\n]*)')
re_wm=re.compile(r'[ \t]*(芒果老师资料库[^\n]*|基础过关练)')
re_page_line=re.compile(r'(?m)^\s*页\s*$')
re_ex=re.compile(r'\d+\s*[．.、]')

def strip_title(s):
    orig=s; removed=[]; changed=True
    while changed:
        changed=False
        for rx in (re_head, re_ttype, re_mod, re_wm):
            m=rx.search(s)
            if m and m.end()>=len(s)-2:
                st=m.start()
                if st>0 and s[st-1]=='\n': st-=1
                seg=s[st:m.end()]; s=s[:st].rstrip(); removed.append(seg); changed=True; break
        # 独立成行的孤立「页」页眉碎片（前后为行边界）
        m=re_page_line.search(s)
        if m and m.end()>=len(s)-2:
            st=m.start()
            if st>0 and s[st-1]=='\n': st-=1
            seg=s[st:m.end()]; s=s[:st].rstrip(); removed.append(seg); changed=True
    # 尾部 页 【IMG 残留：删孤立「页 」前缀
    s=re.sub(r'[ \t]*页(?=\s*【IMG:)','',s).rstrip()
    if s.strip()==orig.strip(): return orig,None
    return s,' | '.join(removed)

def safe(s):
    if len(s.strip())<5: return False,'太短'
    if s.count('【')!=s.count('】'): return False,'括号不配对'
    if s.count('【IMG:')>s.count('】'): return False,'IMG残缺'
    if s.rstrip().endswith('【') or s.rstrip().endswith('（'): return False,'尾括号残缺'
    return True,''

ro=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); ro.row_factory=sqlite3.Row
gold=set(x[0] for x in ro.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in ro.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in ro.execute("SELECT qid FROM manual_block"))
plans=[]; drop={}
for q in ro.execute("SELECT * FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    if not (re_head.search(s) or re_ttype.search(s) or re_mod.search(s) or re_wm.search(s) or re_page_line.search(s)): continue
    m=re_head.search(s) or re_ttype.search(s) or re_mod.search(s) or re_wm.search(s) or re_page_line.search(s)
    if m.end()<len(s)-6: continue
    ns,rem=strip_title(s)
    if not rem: continue
    ok,reason=safe(ns)
    if ok and re_ex.search(rem): ok,reason=False,'例题粘连'
    if ok: plans.append((q,rem,ns))
    else: drop[qid]=reason

b={'total':ro.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
   'pool':ro.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]}
print('基线',b,'计划剥离',len(plans),'剔除',len(drop))
from collections import Counter
print('剔除原因',Counter(drop.values()))
import random
random.seed(7)
for q,rem,ns in random.sample(plans,min(20,len(plans))):
    print('#%d rid%s [%s] 剥:%s'%(q['id'],q['resource_id'],q['qtype'],rem.replace(chr(10),'/')[:50]))
    print('   NEW:',repr(ns[-70:]))
ro.close()
if not APPLY:
    print('\n[dry-run] 未写库。--apply 落盘。'); sys.exit(0)

ts=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
bk=os.path.join(config.DATA_DIR,'backup',f'd35_{ts}'); os.makedirs(bk,exist_ok=True)
w=sqlite3.connect(config.DB_PATH,timeout=300); w.row_factory=sqlite3.Row
w.execute("PRAGMA busy_timeout=900000")
for q,rem,ns in plans:
    qid=q['id']
    old=dict(q)
    json.dump(old,open(os.path.join(bk,f'{qid}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    w.execute("UPDATE questions SET stem=? WHERE id=?",(ns,qid))
    w.execute("""INSERT INTO _pool_del_bak_full(qid,rid,src,qtype,has_answer,stem,options,answer,analysis,images,at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D35',q['qtype'],q['has_answer'],old['stem'],old['options'],old['answer'],old['analysis'],old['images'],ts))
    w.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (qid,q['resource_id'],'D35-FIX','FIX','剥离题干尾部模块/题型标题残尾与水印页眉；答案/解析/选项/图片不动','d35',ts))
    w.execute("""UPDATE resources SET question_count=(SELECT COUNT(*) FROM questions WHERE resource_id=?),
        answer_count=(SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=1) WHERE id=?""",
        (q['resource_id'],q['resource_id'],q['resource_id']))
w.commit()
after={'total':w.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
       'pool':w.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0],
       'golden':w.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0],
       'answers':w.execute("SELECT COUNT(*) FROM answers").fetchone()[0],
       'manual':w.execute("SELECT COUNT(*) FROM manual_block").fetchone()[0]}
print('已落盘 备份',bk,'基线',after)
w.close()
