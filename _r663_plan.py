import sys, re, json, difflib
sys.path.insert(0, r"E:\jin\netclass")
import db, parser, pymupdf
RID=731663
P=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
# --- 原卷：按题型切 学生版/解析版 ---
d=pymupdf.open(P)
def norm(s):
    s=re.sub(r"[ \t\u3000]+","",s or ""); s=re.sub(r"\n+","\n",s)
    s=re.sub(r"第\d+页共\d+页","",s); s=re.sub(r"微信公众号[：:][^\n]{0,20}","",s)
    s=re.sub(r"5\.1认识方程分层练习（学生版）|5\.1认识方程分层练习（解析版）","",s)
    return s
def pn(a,b): return norm("".join(d[i].get_text() for i in range(a,b)))
def secs(t):
    ms=list(re.finditer(r"题型[一二三四五六七八九十]", t)); out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(t); out.append((i+1,t[m.start():e]))
    return out
def build(t):
    qs=[]
    for si,st in secs(t):
        ms=[]; expect=1
        for m in re.finditer(r"\n(\d{1,2})．", st):
            if int(m.group(1))==expect: ms.append((m.start(),m.end())); expect+=1
        for k in range(len(ms)):
            s=ms[k][1]; e=ms[k+1][0] if k+1<len(ms) else len(st)
            qs.append({"sec":si,"no":k+1,"text":st[s:e].strip()})
    return qs
O=build(pn(6,21))
OB={(o["sec"],o["no"]):o["text"] for o in O}
def parse_ans(t):
    z=re.sub(r"\s+","",t)
    m=re.search(r"故选[：:](\w)",z)
    if m: return m.group(1)
    m=re.search(r"故答案为[：:](.+?)(【点评】|$)",z)
    if m: return m.group(1).strip("。．")
    return ""
def parse_anl(t):
    i=t.find("【分析】")
    if i<0: i=t.find("【解答】")
    return t[i:].strip() if i>=0 else ""
# --- parser 结果 ---
r=db.q1("select * from resources where id=?",(RID,))
st,qs,msg,q=parser.parse_resource(r)
main=[x for x in qs if (x.get("seq") or 0)<=40]
print("parser 题数",len(qs),"取前40",len(main))
rows=db.qall("select id,seq,stem,answer,analysis,pickable from questions where resource_id=? order by seq,id",(RID,))
print("库内行",len(rows))
def N(s): return re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9]","",s or "")[:30]
plan=[]
for k,qq in enumerate(main):
    sec,no = k+1, None
    # 顺序对齐：第 k 个题对应 S 列表第 k 个
    pass
S=build(pn(0,6))
print("学生版题数",len(S))
assert len(main)==len(S)==40
out=[]
for k,(sq,ss) in enumerate(zip(main,S)):
    key=(ss["sec"],ss["no"]); o=OB.get(key,"")
    a=parse_ans(o); an=parse_anl(o)
    out.append({"idx":k+1,"sec":ss["sec"],"no":ss["no"],"qtype":sq.get("qtype"),
                "stem":sq.get("stem"),"options":sq.get("options"),"images":sq.get("images"),
                "old_ans":sq.get("answer"),"new_ans":a,"anl_len":len(an),"anl":an})
    # 旧 id 匹配
    nb=N(sq.get("stem"))
    best=None; bs=0
    for row in rows:
        rt=difflib.SequenceMatcher(None, nb, N(row["stem"])).ratio()
        if rt>bs: bs=rt; best=row
    out[-1]["old"]= (best["id"], best["seq"], round(bs,2)) if best else None
json.dump(out, open(r"E:\jin\netclass\data\export\_r663_plan.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
for x in out:
    print("%2d S%d-%-2d %-6s 旧ans=%-10s 新ans=%-12s 解析%d字 旧id=%s" %
          (x["idx"],x["sec"],x["no"],x["qtype"],(x["old_ans"] or "")[:8],(x["new_ans"] or "")[:10],x["anl_len"],x["old"]))

