# -*- coding: utf-8 -*-
import sqlite3, json, re
IMG = re.compile(r'[ \t]*【IMG:[^】]+】[ \t]*')
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
qid = 1176808
stem, = c.execute("select stem from questions where id=?", (qid,)).fetchone()
txt = IMG.sub('', stem)
txt = re.sub(r'（）\s*A．\s*B．\s*C．\s*D．',
             '（） 【IMG:g17648b_p1_1.png】 【IMG:g17648b_p1_2.png】 A． 【IMG:g17648b_p1_3.png】 B． 【IMG:g17648b_p1_4.png】 C． D．',
             txt)
if '【IMG:' not in txt:
    print("!! 选项段未匹配"); raise SystemExit
imgs = re.findall(r'【IMG:([^】]+)】', txt)
c.execute("update questions set stem=?, images=?, cond_bad=0 where id=?", (txt, json.dumps(imgs, ensure_ascii=False), qid))
c.commit(); c.close()
print(repr(txt))
print("图", imgs)
