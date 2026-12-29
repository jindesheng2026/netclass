# -*- coding: utf-8 -*-
"""纠正 #13577/#13578：精确找边界，确认后再写
结构推测：
  #13577 = 第1题题干 + 第1题答案(解:(1)2,0;10,−8;…) + 第63天题题干
  #13578 = 第63天题答案(解:(1)8;…) + 第64天题 + 第65天题 + 45/46/47题 + 标题
"""
import os, sys, re, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
s77 = con.execute("SELECT stem FROM questions WHERE id=13577").fetchone()[0]
s78 = con.execute("SELECT stem FROM questions WHERE id=13578").fetchone()[0]

def show(t, n=90):
    return re.sub(r'【IMG:[^】]+】', '〔图〕', t[:n]).replace('\n', ' ')

# 边界1：第1题答案起点
i_ans = -1
for pat in ('解:(1)2', '解：（1）2', '解:(1）2', '解:(1)'):
    p = s77.find(pat)
    if p >= 0:
        i_ans = p
        print('答案起点模式', pat, '位置', p)
        break
# 边界2：第63天题起点
i63 = s77.find('第63天')
print('\n#13577 长', len(s77), '答案起点', i_ans, '第63天起点', i63)
if i_ans > 0:
    print('题干段结尾:', show(s77[i_ans - 120:i_ans]))
    print('答案段开头:', show(s77[i_ans:i_ans + 150]))
    print('答案段结尾:', show(s77[max(0, i63 - 160):i63]))
print('第63天段开头:', show(s77[i63:i63 + 150]))

# #13578
i64 = s78.find('第64天')
print('\n#13578 长', len(s78), '第64天起点', i64)
print('答案段(第63天)开头:', show(s78[:150]))
print('答案段结尾:', show(s78[max(0, i64 - 160):i64]))
con.close()
