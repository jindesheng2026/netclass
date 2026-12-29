import sys, re
sys.path.insert(0,r"E:\jin\netclass")
import pymupdf as fitz, db
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P); t=d[11].get_text("text", sort=True)
i=t.find("【分析】本题考查了平方差公式")
j=t.find("题型三", i)
an=re.sub(r"[ \t]+","",t[i:j]).strip()
an=re.sub(r"\s*第\d+页共\d.*$","",an).strip()
print(an); print("段长",len(an))
with db.db() as conn:
    c=conn.cursor(); c.execute("PRAGMA busy_timeout=900000")
    c.execute("update questions set analysis=? where resource_id=737469 and pickable=1 and seq=8",(an,))
    print("更新", c.rowcount)
