# -*- coding: utf-8 -*-
r"""fix_wmf_ref.py —— wmf 引用切 png，并清理不存在的（死链）

背景：解析时题库同时导出了 .wmf 和 .png，但 DB 里写的是 .wmf。
浏览器不支持 WMF，所以公式全变成破图。#1235314 的解析里
`第1排有 【IMG:p8766_067.wmf】 个座位` 就是这样。

两阶段：
  1) 全库 `.wmf】` → `.png】`
  2) 扫描 png 引用，文件不存在的整段删掉（这些 wmf 本来就没导出，
     留着只会显示破图）。按 resource_id 缓存目录清单，避免百万次 stat。
"""
import sqlite3, re, os, sys

DB = r'E:\jin\netclass\data\app.db'
MED = r'E:\jin\netclass\data\media'
APPLY = '--apply' in sys.argv
I = re.compile(r'【IMG:([^】]*\.png)】')

c = sqlite3.connect(DB)

if APPLY:
    q = ("select count(*) from questions where stem like '%.wmf】%' or options like '%.wmf】%' "
         "or answer like '%.wmf】%' or analysis like '%.wmf】%'")
    print('剩余 wmf 引用题', c.execute(q).fetchone()[0])
    c.execute("""update questions set
        stem=replace(stem,'.wmf】','.png】'),
        options=replace(options,'.wmf】','.png】'),
        answer=replace(answer,'.wmf】','.png】'),
        analysis=replace(analysis,'.wmf】','.png】')""")
    c.commit()
    print('阶段1 完成，残留', c.execute(q).fetchone()[0])

rows = c.execute("select id,resource_id,stem,options,answer,analysis from questions "
                 "where stem like '%.png】%' or options like '%.png】%' "
                 "or answer like '%.png】%' or analysis like '%.png】%'").fetchall()
print('含 png 引用的题', len(rows))

cache = {}


def listing(rid):
    if rid not in cache:
        try:
            cache[rid] = set(os.listdir(os.path.join(MED, str(rid))))
        except OSError:
            cache[rid] = set()
    return cache[rid]


stat = {'q': 0, 'drop': 0}
for qid, rid, s, o, a, an in rows:
    have = listing(rid)
    news, changed = [], False
    for f in (s, o, a, an):
        if not f or '.png】' not in f:
            news.append(f)
            continue
        out = []
        for m in I.finditer(f):
            if m.group(1) in have:
                out.append(m.group(0))
            else:
                stat['drop'] += 1
                changed = True
        nf = f
        if changed:
            # 用 replace 逐处删除，保持其余文本原样
            for m in I.finditer(f):
                if m.group(1) not in have:
                    nf = nf.replace(m.group(0), '', 1)
        news.append(nf)
    if changed:
        stat['q'] += 1
        if APPLY:
            c.execute('update questions set stem=?,options=?,answer=?,analysis=? where id=?',
                      (news[0], news[1], news[2], news[3], qid))
if APPLY:
    c.commit()
print('死链标记清除：%d 题 / %d 处' % (stat['q'], stat['drop']))
if APPLY:
    print('池内', c.execute('select count(*) from questions where pickable=1').fetchone()[0])
    print('池内残留 wmf', c.execute("select count(*) from questions where pickable=1 and "
                                    "(stem like '%.wmf】%' or analysis like '%.wmf】%')").fetchone()[0])
c.close()
