import sys, random; sys.path.insert(0,r"E:\jin\netclass")
import db, textkit, parser
random.seed(7)
rows=db.qall("select id,name,path,subject,grade from resources where ext='.docx' and parse_status='parsed' and subject='数学' and stage='初中' and question_count>0")
print("候选卷",len(rows))
sample=random.sample(rows,20)
tot_q=tot_diff=0; vol_diff=0
for r in sample:
    try:
        lines,_=textkit.extract_docx(r["path"])
        lines=parser.clean_lines(lines)
        qs=parser.parse_lines(lines, unit_hint=r["grade"] or "", subject=r["subject"] or "", keep_num=True)
    except Exception as e:
        print("跳过",r["id"],e); continue
    old=db.qall("select id,src_seq,stem from questions where resource_id=?",(r["id"],))
    om={q["src_seq"]:(q["stem"] or "") for q in old if q["src_seq"]}
    nd=0; nq=0
    for q in qs:
        k=q.get("_num")
        if k is None or k not in om: continue
        nq+=1
        if (q.get("stem") or "").strip()!=om[k].strip(): nd+=1
    tot_q+=nq; tot_diff+=nd
    if nd: vol_diff+=1
    print("卷%d 库%2d题 对齐%2d题 有差异%2d题"%(r["id"],len(old),nq,nd))
print("="*40)
print("抽样 %d 卷，对齐 %d 题，其中 %d 题与当前引擎重解析结果不同（%.1f%%）"%(len(sample),tot_q,tot_diff,100.0*tot_diff/max(tot_q,1)))
print("有差异的卷：%d / %d"%(vol_diff,len(sample)))
