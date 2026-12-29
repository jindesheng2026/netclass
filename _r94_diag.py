# -*- coding: utf-8 -*-
import sqlite3, json, re
DB=r"E:\jin\netclass\data\app.db"
ids="""1680999 1696682 1721028 2184979 1895507 1252759 1953306 1965198 1948807
1277581 1786097 2109015 1968281 1942530 1949183 1953034 1271974 1272093
1282443 1945589 1292774 1562612 1956824 1291840 1283556 2132125 2259557
2105244 1846805 1864612 2110349 2108356 1967995 2129341 1968495 2127097
1749805 1702090 1928054 1893279 1887538 1288704 1293744 1955370""".split()
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
res=[]
for i in ids:
    r=cur.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images,has_answer,opts_bad,txt_bad FROM questions WHERE id=?",(i,)).fetchone()
    if not r: res.append((i,"库内不存在",[])); continue
    stem=r["stem"] or ""; ans=r["answer"] or ""; opt=r["options"] or ""; ana=r["analysis"] or ""
    why=[]
    # 选项
    opts=None
    try:
        if opt.strip(): opts=json.loads(opt)
    except: opts=None
    if r["qtype"] in ("choice","multi","judge"):
        if opts is None: why.append("选项非JSON")
        elif not opts: why.append("选项空")
        else:
            blanks=[o for o in opts if not str(o).strip()]
            if blanks: why.append("选项含空项")
    # 解析空
    if not ana.strip(): why.append("解析空")
    # 题干混入答案/解析
    if re.search(r"【答案】|【解析】|故选|不符合题意|故正确|解：", stem): why.append("题干混答案/解析")
    # 答案混入题干词
    # 残文
    if re.search(r"[Äíìîï]", stem+ans+ana): why.append("乱码残文")
    if re.search(r"【IMG:\s*$", stem+ans+ana): why.append("IMG未闭合")
    # 答案整图
    if re.fullmatch(r"[\s【IMG:\w.】_a-z0-9]+", ans) and "IMG" in ans: why.append("答案整图")
    if len(stem.strip())<8: why.append("题干过短")
    if why: res.append((str(r["id"]),f"rid={r['resource_id']} {r['qtype']}",why))
print("可疑题数:",len(res))
for a,b,w in res:
    print(f"#{a} {b}  -> {', '.join(w)}")
con.close()
