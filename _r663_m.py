import sys, re, json, difflib
sys.path.insert(0, r"E:\jin\netclass")
import db, parser

def norm(s):
    s=re.sub(r"【IMG:[^】]*】","",s or "")
    s=re.sub(r"[（(]\s*[)）]","",s)
    s=re.sub(r"[^\u4e00-\u9fa5A-Za-z0-9＝=+\-*/^²³]","",s)
    return s[:60]

for rid in (731663,737469):
    r=db.q1("select * from resources where id=?",(rid,))
    st,qs,msg,q=parser.parse_resource(r)
    stu=[x for x in qs if not re.search(r"【分析】|【解答】|【点评】|故选：", x.get("analysis") or "") and not re.search(r"【分析】|【解答】|【点评】|故选：", x.get("stem") or "")]
    sol=[x for x in qs if x not in stu]
    print("="*80); print("RID",rid,"总",len(qs),"学生版",len(stu),"解析版段",len(sol))
    for s in stu:
        ns=norm(s.get("stem"))
        best=None;bs=0
        for a in sol:
            ratio=difflib.SequenceMatcher(None, ns, norm(a.get("stem"))).ratio()
            if ratio>bs: bs=ratio;best=a
        ans=(best.get("answer") if best else "") or ""
        print("seq%-3s 旧答案 %-14s 新答案 %-16s 相似 %.2f  解析段seq=%s | %s"
              % (s.get("seq"), (s.get("answer") or "")[:12], ans[:14], bs, best.get("seq") if best else "-", ns[:34]))
