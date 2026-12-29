# -*- coding: utf-8 -*-
import os,sys,sqlite3,re
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
LEAD=['【答案】','【分析】','【详解】','【思路点拨】','【思路分析】','【名师详解】','【解题过程】','【解答】','【解析】']
rows=db.execute("SELECT id,resource_id rid,qtype,has_answer,stem,answer,analysis FROM questions WHERE pickable=1").fetchall()
stat={'single_ans':0,'multi_ans':0,'ans_match':0,'ans_mismatch':0,'variant':0}
multi=[]; mismatch=[]
for r in rows:
    stem=r['stem'] or ''
    if not any(t in stem for t in LEAD): continue
    ans=(r['answer'] or '').strip()
    if not (r['analysis'] or '').strip(): pass
    nans=stem.count('【答案】')
    has_var=len(re.findall(r'变式|例\s*\d|类型[一二三四五六七八九十]|方法总结',stem))
    if nans>=2:
        stat['multi_ans']+=1
        if len(multi)<10: multi.append((r['id'],r['rid'],nans,has_var))
        continue
    if nans==1:
        stat['single_ans']+=1
        # 一致性：ANS 去标点后是否为 stem【答案】段子串
        seg=stem.split('【答案】',1)[1]
        seg=re.split(r'【分析】|【详解】|【思路点拨】|【解题过程】|【解答】|【解析】',seg)[0]
        ans_clean=re.sub(r'[．。\s；;，,、]','',ans)
        seg_clean=re.sub(r'[．。\s；;，,、]','',seg)
        if ans_clean and ans_clean in seg_clean:
            stat['ans_match']+=1
        else:
            stat['ans_mismatch']+=1
            if len(mismatch)<10: mismatch.append((r['id'],r['rid'],repr(ans),seg_clean[:40]))
    if has_var: stat['variant']+=1
print(stat)
print('--- 多【答案】(多题串揉) ---')
for x in multi: print(x)
print('--- 单【答案】ANS不一致 ---')
for x in mismatch: print(x)
db.close()
