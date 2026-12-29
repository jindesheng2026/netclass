import sys; sys.path.insert(0,r"E:\jin\netclass")
import textkit, parser, db
r=db.q1("select path,subject,stage,grade from resources where id=739072")
lines,_=textkit.extract_docx(r["path"])
lines=parser.clean_lines(lines)
qs=parser.parse_lines(lines, unit_hint=r["grade"] or "", subject=r["subject"] or "", keep_num=True)
print("题数",len(qs))
for q in qs:
    if "双十一" in (q.get("stem") or ""):
        print("num",q.get("_num"),"qtype",q.get("qtype"))
        print("STEM>>>"); print(q.get("stem")[:600])
        print("ANS>>>",q.get("answer")[:160])
