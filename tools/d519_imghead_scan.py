# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, glob, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
MED=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT * FROM questions WHERE pickable=1").fetchall()
HEAD=re.compile(r'【IMG:([^】\n]*)')
ok=re.compile(r'【IMG:[^】\n]{1,160}】')
bad=[]
for r in rows:
    q={"id":r["id"],"rid":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"] or "","options":r["options"] or "","answer":r["answer"] or "",
       "analysis":r["analysis"] or "","images":r["images"] or ""}
    if not any("【IMG:" in (q[f] or "") for f in ("stem","options","answer","analysis")): continue
    # 提取未闭合片段
    for f in ("stem","options","answer","analysis"):
        v=q[f]
        if "【IMG:" not in v: continue
        n=v.count("【IMG:")-len(ok.findall(v))
        if n<=0: continue
        for m in HEAD.finditer(v):
            frag=m.group(1)
            # 该片段后面是否有闭合】（即被算 ok）
            after=v[m.start():m.start()+200]
            if "】" in after[:len(frag)+3]: continue
            bad.append((r["id"],r["resource_id"],f,frag[:50]))
print("断头 IMG 片段数:",len(bad)," 涉及题:",len(set(b[0] for b in bad)))
# 形态分类
ext=collections.Counter()
for b in bad:
    f=b[3]
    if re.search(r'\.(png|jpg|jpeg|gif|bmp)$',f): ext["扩展名还在"]+=1
    elif re.search(r'\.(png|jpg|jpeg|gif|bmp)',f): ext["扩展名被切"]+=1
    else: ext["名字被吞"]+=1
print("形态:",dict(ext))
# 磁盘找回：rid 目录下文件名前缀匹配
def media_files(rid):
    d=os.path.join(MED,str(rid))
    if not os.path.isdir(d): return []
    return os.listdir(d)
recover=0; noredir=0; noprefix=0
sample=[]
for b in bad[:60]:
    rid=b[1]; files=media_files(rid)
    if not files: noredir+=1; continue
    pref=re.sub(r'[^\w一-龥]','',b[3])[:6]
    hit=[x for x in files if pref and pref in x]
    if hit: recover+=1; sample.append((b[0],rid,b[3],hit[:2]))
    else: noprefix+=1
print("前60: 有目录可找回=%d 无目录=%d 目录内无匹配=%d"%(recover,noredir,noprefix))
for s in sample[:12]: print("  #%d rid=%s 断「%s」->%s"%s)
con.close()
