# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, collections
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
TYPE_RE=re.compile(r"类型[一二三四五六七八九十]+、")
GUIDE=[("type_title",TYPE_RE),
       ("method_summary",re.compile(r"(规律)?方法总结")),
       ("tips",re.compile(r"解题技巧|技巧提炼"))]
rows=[]; guide_cnt=collections.Counter(); subj_cnt=collections.Counter()
for r in c.execute("""SELECT q.id,q.resource_id rid,q.seq,q.qtype,q.stem,
  q.pickable,q.is_final,q.opts_bad,q.has_answer,r.subject,r.name
  FROM questions q LEFT JOIN resources r ON r.id=q.resource_id"""):
    s=r['stem'] or ""
    if not s: continue
    lines=s.split("\n")
    tags={k:False for k,_ in GUIDE}
    guide_lines={}
    for li,l in enumerate(lines):
        for k,rx in GUIDE:
            if rx.search(l):
                tags[k]=True; guide_lines.setdefault(k,li)
    if not any(tags.values()): continue
    # 误伤排除：关键词只出现在首行（卷标题）
    body_lines=lines[1:]
    body_hit=any(rx.search("\n".join(body_lines)) for _,rx in GUIDE)
    subj=(r['subject'] or "").strip()
    subj_cnt[subj]+=1
    for k,v in tags.items():
        if v: guide_cnt[k]+=1
    inpool=int(r['pickable'] or 0) and int(r['is_final'] or 1) and int(r['opts_bad'] or 0)==0 and int(r['has_answer'] or 0)==1
    rows.append({"id":r['id'],"rid":r['rid'],"seq":r['seq'],"qtype":r['qtype'],
        "subject":subj,"type_title":int(tags['type_title']),
        "method_summary":int(tags['method_summary']),"tips":int(tags['tips']),
        "body_hit":int(body_hit),"inpool":int(inpool),
        "name":(r['name'] or "")[:44]})
print("命中",len(rows),"在池",sum(x['inpool'] for x in rows))
print("引导词",dict(guide_cnt)); print("学科",dict(subj_cnt))
# 收紧：body_hit=1（残文不在首行卷标题）
tight=[x for x in rows if x['body_hit']]
print("收紧(尾部/正文残文)",len(tight),"在池",sum(x['inpool'] for x in tight))
print("收紧学科",dict(collections.Counter(x['subject'] for x in tight)))
print("收紧题型",dict(collections.Counter(x['qtype'] for x in tight)))
with open(r"data\export\讲义段落混入题干候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
c.close()
