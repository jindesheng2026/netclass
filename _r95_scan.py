# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row

def clean(a):
    a=(a or "").strip()
    a=re.sub(r"[．.。，,；;：:\s　]+$","",a)
    return a

def placeholder(a):
    return a in ("","见试题解答内容","见解析","略","见答案") or "【IMG:" in a

lead_bad=re.compile(r"^\s*[一二三四五六七八九十\d]+[．.、]")
title_bad=re.compile(r"选一选|填一填|算一算|画一画|连一连|题型|专题|练习")

tail=[]; mid=[]
for r in c.execute("SELECT id,resource_id,seq,stem,answer,has_answer FROM questions WHERE qtype='fill'"):
    ans=clean(r["answer"])
    if placeholder(ans) or len(ans)>30: continue
    stem=r["stem"] or ""
    if title_bad.search(stem[:20]): continue
    # answer 子串出现在 stem
    idx=stem.find(ans)
    if idx<0: continue
    # 两侧空格/填空痕迹
    before=stem[:idx]; after=stem[idx+len(ans):]
    if not (re.search(r"[\s　＝=是为到]$", before) or before==""): continue
    rec=(r["id"],r["resource_id"],r["seq"],ans,stem[:60])
    # 中段：答案后还紧跟逗号/顿号 + 文字（多空中间位）
    if re.match(r"^\s*[，,、]", after) and len(after.strip())>2:
        mid.append(rec)
    else:
        tail.append(rec)

print("尾部空位入空:",len(tail))
print("中段多空入空:",len(mid))
for name,rows in [("填空答案入空_尾部候选_20261216.csv",tail),("填空答案入空_中段多空候选_20261216.csv",mid)]:
    out=os.path.join("data","export",name)
    with open(out,"w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f); w.writerow(["id","rid","seq","answer","stem"])
        w.writerows(rows)
    print("->",name,len(rows))
c.close()
