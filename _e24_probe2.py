# -*- coding: utf-8 -*-
import sqlite3, re
DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
PUNC = re.compile(r"[\s\u3000（）()\[\]{}【】<>《》〈〉,，.。、;；:：!！?？\-—－_~·…\"'“”‘’/\\|＝=+*%#&@^$￥]")
IMG = re.compile(r"【IMG:[^】]*】")
OPCH = set("＜＞＝=≤≥≠<>√×✕÷+－-")
other = []
for qid, a in con.execute("select id,answer from questions where answer is not null and trim(answer)<>''"):
    if PUNC.sub("", IMG.sub("", a)) == "" and "【IMG:" not in a:
        if not set(re.sub(r"\s+", "", IMG.sub("", a))) <= OPCH:
            other.append((qid, a))
print("非运算符但去标点为空:", len(other))
for x in other[:12]:
    print(x)
print("=== 空答案但 has_answer=1 抽样")
rows = con.execute("select id,qtype,substr(stem,1,60),images from questions where trim(coalesce(answer,''))='' and has_answer=1 limit 12").fetchall()
for r in rows:
    print(r)
print("总数", con.execute("select count(*) from questions where trim(coalesce(answer,''))='' and has_answer=1").fetchone()[0])
print("其中 qtype 分布", con.execute("select qtype,count(*) from questions where trim(coalesce(answer,''))='' and has_answer=1 group by qtype").fetchall())
print("其中 images 非空", con.execute("select count(*) from questions where trim(coalesce(answer,''))='' and has_answer=1 and coalesce(images,'')<>''").fetchone()[0])
