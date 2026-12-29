# -*- coding: utf-8 -*-
import csv, sqlite3, os, re, json
from collections import Counter
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=[r for r in csv.DictReader(open(os.path.join(OUT,"_p07_回源台账_20261216.csv"),encoding="utf-8-sig")) if r["档位"]=="A_优先核对"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

def opts_scattered(opts):
    """返回(是否JSON, 项数, 散落选项数, 明细)"""
    try:
        o=json.loads(opts) if opts and opts.strip() else []
    except: return False,0,0,"选项非JSON"
    if not isinstance(o,list): return False,0,0,"选项非数组"
    bad=0; detail=[]
    for i,x in enumerate(o):
        s=str(x).strip()
        # 散落：含堆叠数字重复 / 多个运算符挤在一项 / 过短
        nums=re.findall(r"\d",s)
        ops=re.findall(r"[≤≥＜＞=+\-−/xXyYaAbBmn]",s)
        if len(nums)>=4 or len(ops)>=5 or len(s)<=1:
            bad+=1; detail.append(f"[{i}]{s[:24]}")
    return True,len(o),bad,"; ".join(detail)

qtype=Counter(); ans=Counter(); cat=Counter()
out=[]
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,opts_bad FROM questions WHERE id=?",(r["id"],)).fetchone()
    if not q: cat["库内缺题"]+=1; continue
    qtype[q["qtype"]]+=1
    ans_kind = "空" if not (q["answer"] or "").strip() else ("答案图" if "IMG" in (q["answer"] or "") else "文本")
    ans[ans_kind]+=1
    ok,n,bad,detail=opts_scattered(q["options"])
    stem_tail = bool(re.search(r"[\d\s]+$",(q["stem"] or "").strip()))  # 末尾挂数字/空格
    if not ok: tag="选项非JSON-回源"
    elif n!=4: tag=f"选项数{n}-回源"
    elif bad>0: tag="选项散落-回源"
    else: tag="选项健全-可核回池"
    if ans_kind=="空": tag="答案空-回源"
    cat[tag]+=1
    out.append({"id":q["id"],"rid":q["resource_id"],"seq":q["seq"],"qtype":q["qtype"],
        "tag":tag,"ans":ans_kind,"opts_n":n,"bad_opts":bad,"stem_tail":int(stem_tail),
        "answer":(q["answer"] or "")[:20],"stem":(q["stem"] or "")[:50],"detail":detail[:80]})

print("题量:",len(out))
print("题型:",dict(qtype))
print("答案形态:",dict(ans))
print("分类:",dict(cat))
# 落台账
p=os.path.join(OUT,"_r95_A档预检分类_20261216.csv")
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print("台账:",p)
con.close()
