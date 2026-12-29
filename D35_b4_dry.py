# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
db=sqlite3.connect(r'file:%s?mode=ro'%config.DB_PATH,uri=True); db.row_factory=sqlite3.Row
EX={1203066,1202862,1048129,143400,807060}
gold=set(x[0] for x in db.execute("SELECT qid FROM golden_truth"))
answ=set(x[0] for x in db.execute("SELECT question_id FROM answers"))
mb=set(x[0] for x in db.execute("SELECT qid FROM manual_block"))

# 尾部标题/标签行
re_head=re.compile(r'[ \t]*[一二三四五六七八九十百]+、[^\n（）()]{2,22}（共\s*\d+\s*小题[^）]*）')
re_ttype=re.compile(r'[ \t]*（题型[一二三四五六七八九十]+）')
re_mod=re.compile(r'[ \t]*(页\s*基础过关练|题型[一二三四五六七八九十]\s*[^\n]*)')

def strip_title(s):
    """返回 (new_stem, removed) ; removed=剥离片段或 None"""
    orig=s
    # 循环剥离末尾标题行（可能多行标签：页 基础过关练 + 题型X）
    changed=True; removed=[]
    while changed:
        changed=False
        for rx in (re_head, re_ttype, re_mod):
            m=rx.search(s)
            if m and m.end()>=len(s)-2:  # 标题在末尾
                # 前导换行一并剥
                st=m.start()
                if st>0 and s[st-1]=='\n': st-=1
                seg=s[st:m.end()]
                s=s[:st].rstrip()
                removed.append(seg)
                changed=True
                break
    if s.strip()==orig.strip(): return orig, None
    return s, ' | '.join(removed)

rows=[]
for q in db.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE pickable=1"):
    qid=q['id']
    if qid in EX or qid in gold or qid in answ or qid in mb: continue
    s=q['stem'] or ''
    # 仅尾部标题候选
    if not (re_head.search(s) or re_ttype.search(s) or re_mod.search(s)): continue
    m=re_head.search(s) or re_ttype.search(s) or re_mod.search(s)
    if m.end()<len(s)-6: continue
    ns,rem=strip_title(s)
    if rem:
        rows.append((q,rem,ns))
print('可剥离',len(rows))
for q,rem,ns in rows[:50]:
    print('#%d rid%s [%s] 剥:%s'%(q['id'],q['resource_id'],q['qtype'],rem.replace(chr(10),' / ')))
    print('   OLD:',repr((q['stem'] or '')[-70:]))
    print('   NEW:',repr(ns[-70:]))
db.close()
