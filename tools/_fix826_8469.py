# -*- coding: utf-8 -*-
import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")

# --- 1176826 地铁题：补图1，图1 图2 并列 ---
qid = 1176826
stem, = c.execute("select stem from questions where id=?", (qid,)).fetchone()
old = "【IMG:g17648_p5_16.png】"
new_block = "【IMG:g17648b_p5_fig1.png】\n【IMG:g17648_p5_16.png】"
if old not in stem:
    print("!! 1176826 未找到图2标记"); 
else:
    s2 = stem.replace(old, new_block, 1)
    imgs = re.findall(r'【IMG:([^】]+)】', s2)
    c.execute("update questions set stem=?, images=? where id=?", (s2, json.dumps(imgs, ensure_ascii=False), qid))
    print("1176826 ->", imgs)

# --- 1178469 统计题：删错配几何图 + 出池 ---
qid = 1178469
stem, = c.execute("select stem from questions where id=?", (qid,)).fetchone()
s2 = re.sub(r'[ \t]*【IMG:[^】]+】[ \t]*', '', stem).rstrip()
c.execute("update questions set stem=?, images='[]', cond_bad=1, "
          "cond_reason=? where id=?",
          (s2, "题干选项数值缺失，配图为无关几何图，无法作答", qid))
print("1178469 ->", repr(s2[:120]))

c.commit(); c.close()
