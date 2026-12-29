import pymupdf as fitz, re, json
P=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
d=fitz.open(P)
def norm(s):
    s=re.sub(r"[ \t\u3000]+","",s or "")
    s=re.sub(r"\n+","\n",s)
    s=re.sub(r"第\d+页共\d+页","",s)
    s=re.sub(r"微信公众号[：:][^\n]{0,20}","",s)
    s=re.sub(r"5\.1认识方程分层练习（学生版）|5\.1认识方程分层练习（解析版）","",s)
    return s
def pn(a,b): return norm("".join(d[i].get_text() for i in range(a,b)))
def secs(t):
    ms=list(re.finditer(r"题型[一二三四五六七八九十]", t)); out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(t)
        out.append((i+1,t[m.start():e]))
    return out
def build(t):
    qs=[]
    for si,st in secs(t):
        ms=[];
        expect=1
        for m in re.finditer(r"\n(\d{1,2})．", st):
            if int(m.group(1))==expect: ms.append((m.start(),m.end())); expect+=1
        for k in range(len(ms)):
            s=ms[k][1]; e=ms[k+1][0] if k+1<len(ms) else len(st)
            qs.append({"sec":si,"no":k+1,"text":st[s:e].strip()})
    return qs
S=build(pn(0,6)); O=build(pn(6,21))
OB={(o["sec"],o["no"]):o["text"] for o in O}
def parse_ans(t):
    z=re.sub(r"\s+","",t)
    m=re.search(r"故选[：:](\w)",z)
    if m: return m.group(1)
    m=re.search(r"故答案为[：:](.+?)(【点评】|$)",z)
    if m: return m.group(1).strip("。．")
    return ""
OPRE=re.compile(r"A．([\s\S]*?)B．([\s\S]*?)C．([\s\S]*?)D．([\s\S]*)$")
optcache=[]
for s in S:
    txt=s["text"]
    o=OB.get((s["sec"],s["no"]),"")
    a=parse_ans(o)
    m=OPRE.search(txt)
    if m and m.start()>10:
        stem=txt[:m.start()].strip(); opts=["A．"+m.group(1).strip(),"B．"+m.group(2).strip(),"C．"+m.group(3).strip(),"D．"+m.group(4).strip()]
        qt="choice"
    else:
        stem=txt.strip(); opts=[]; qt="fill" if "________" in txt else "solve"
    anal=""
    if "【分析】" in o or "【解答】" in o:
        st=o.find("【分析】")
        if st<0: st=o.find("【解答】")
        anal=o[st:]
    optcache.append({"sec":s["sec"],"no":s["no"],"qtype":qt,"stem":stem,"options":opts,"answer":a,"analysis":anal})
json.dump(optcache, open(r"E:\jin\netclass\data\export\_r663_q.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
for q in optcache:
    print("S%d-%-2d %-6s ans=%-14s opts=%d | %s" % (q["sec"],q["no"],q["qtype"],q["answer"][:12],len(q["options"]),q["stem"][:50].replace("\n"," ")))
