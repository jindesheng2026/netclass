# -*- coding: utf-8 -*-
"""#13577/#13578 处置（dry / apply）
1) #13577.analysis ← #13578 前段（到「第64天」之前）
2) #13578 标记 txt_bad=1（答案是题干/多题混切），pickable=0
"""
import os, sys, json, re, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

q77 = cur.execute("SELECT id, analysis, has_answer, pickable, seq FROM questions WHERE id=13577").fetchone()
q78 = cur.execute("SELECT id, stem, txt_bad, txt_reason, pickable FROM questions WHERE id=13578").fetchone()
s = q78[1]
cut = s.find('第64天')
ans = s[:cut].strip()
print('切点', cut, '答案长度', len(ans), '图', ans.count('【IMG:'))
print('答案开头:', re.sub(r'【IMG:[^】]+】', '〔图〕', ans[:120]).replace('\n', ' '))
print('#13577 现状 analysis len', len(q77[1] or ''), 'has_answer', q77[2], 'pickable', q77[3])
print('#13578 现状 txt_bad', q78[2], q78[3], 'pickable', q78[4])

if DRY:
    print('\n[DRY] 不写库。设 APPLY=1 执行。')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_13578_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    with open(bak, 'w', encoding='utf-8') as f:
        json.dump({'13577_before': {'analysis': q77[1], 'has_answer': q77[2], 'pickable': q77[3]},
                   '13578_before': {'stem': s, 'txt_bad': q78[2], 'txt_reason': q78[3], 'pickable': q78[4]}},
                  f, ensure_ascii=False)
    print('备份', bak)
    cur.execute("UPDATE questions SET analysis=? WHERE id=13577", (ans,))
    cur.execute("""UPDATE questions SET txt_bad=1, pickable=0,
                   txt_reason=? WHERE id=13578""",
                ('题干是上一题的解答（解:(1)8;…）+ 后续第64/65天等多题连排，未切分；答案段已回填 #13577',))
    con.commit()
    print('已写入')
    print('复核 #13577 analysis len', cur.execute("SELECT length(analysis) FROM questions WHERE id=13577").fetchone()[0])
    print('复核 #13578 txt_bad/pickable', cur.execute("SELECT txt_bad, txt_reason, pickable FROM questions WHERE id=13578").fetchone())
con.close()
