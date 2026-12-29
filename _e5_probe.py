import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, parser, textkit
rid=35005
r=db.q1("select id,name,path,ext,grade from resources where id=?",(rid,))
print(r["path"]); print(r["ext"], r["grade"])
qs=db.qall("select seq,src_seq,stem,answer from questions where resource_id=? order by seq limit 5",(rid,))
for q in qs: print(repr(q["seq"]),repr(q["src_seq"]),repr((q["stem"] or "")[:60]),repr((q["answer"] or "")[:20]))
lines,_=textkit.extract_text_lines(r["path"],media_dir=None,prefix="p%d"%rid)
print("抽取行数",len(lines))
for ln in lines[:12]: print("  |",repr(ln[:70]))
print("clean 后",len(parser.clean_lines(lines)))
print("NUM 匹配行数",sum(1 for ln in parser.clean_lines(lines) if parser.NUM_LINE.match(ln)))
