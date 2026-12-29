# -*- coding: utf-8 -*-
import sqlite3, re, sys
sys.path.insert(0, r"E:\jin\netclass")
import _e24_headfoot as H

con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
# 1 题干残留
bad = 0
rows = con.execute("select id,stem from questions where stem like '%http%' or stem like '%www.%' or stem like '%资源网%' or stem like '%教育网%' or stem like '%学科网%' or stem like '%c-n-j-y%' or stem like '%cnjy%'").fetchall()
for qid, s in rows:
    for ln in s.split("\n"):
        t = ln.strip()
        if H.URL.search(t) or H.SITE.search(t) or H.DOM.search(t) or H.NOISE.search(t):
            bad += 1
            if bad <= 5:
                print("残留", qid, repr(t))
print("题干仍含水印的行", bad)
print("题干为空", con.execute("select count(*) from questions where stem is null or trim(stem)=''").fetchone()[0])
# 2 答案只剩符号
PUNC = re.compile(r"[\s\u3000（）()\[\]{}【】<>《》〈〉,，.。、;；:：!！?？\-—－_~·…\"'“”‘’/\\|＝=+*%#&@^$￥]")
IMG = re.compile(r"【IMG:[^】]*】")
junk = 0
for qid, a in con.execute("select id,answer from questions where answer is not null and trim(answer)<>''"):
    if PUNC.sub("", IMG.sub("", a)) == "" and "【IMG:" not in a:
        junk += 1
print("答案仍只剩标点(无图)", junk)
print("答案空 且 has_answer=0", con.execute("select count(*) from questions where trim(coalesce(answer,''))='' and has_answer=0").fetchone()[0])
print("答案空 但 has_answer=1", con.execute("select count(*) from questions where trim(coalesce(answer,''))='' and has_answer=1").fetchone()[0])
print("备份表 rowcount:", con.execute("select count(*) from _d420_head_bak").fetchone()[0], con.execute("select count(*) from _d420_sym_bak").fetchone()[0])
