# -*- coding: utf-8 -*-
"""纠正写入：题干 0..1325，答案 1325..2175，第63天段 2175.. 存盘；#13578 改准确标注"""
import os, sys, json, re, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

s = cur.execute("SELECT stem FROM questions WHERE id=13577").fetchone()[0]
i_ans = s.find('解:')
i63 = s.find('第63天')
assert 0 < i_ans < i63 < len(s), (i_ans, i63, len(s))
head, ans, t63 = s[:i_ans].strip(), s[i_ans:i63].strip(), s[i63:].strip()
def r(t, n=90):
    return re.sub(r'【IMG:[^】]+】', '〔图〕', t[:n]).replace('\n', ' ')
print('题干 len', len(head), '图', head.count('【IMG:'), '| 尾:', r(head[-90:], 90))
print('答案 len', len(ans), '图', ans.count('【IMG:'), '| 头:', r(ans), '| 尾:', r(ans[-70:], 70))
print('第63天 len', len(t63), '图', t63.count('【IMG:'), '| 头:', r(t63))
print('#13577 当前 analysis len', cur.execute("SELECT length(analysis) FROM questions WHERE id=13577").fetchone()[0])

if DRY:
    print('\n[DRY]')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_13577_fix_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    row = cur.execute("SELECT stem, analysis, has_answer, pickable FROM questions WHERE id=13577").fetchone()
    json.dump({'before': {'stem': row[0], 'analysis': row[1], 'has_answer': row[2], 'pickable': row[3]},
               'after': {'stem': head, 'analysis': ans, 't63': t63}},
              open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak)
    cur.execute("UPDATE questions SET stem=?, analysis=? WHERE id=13577", (head, ans))
    tp = os.path.join(BASE, 'data', 'export', 'D9B_31777_未入库题_第63天.txt')
    open(tp, 'w', encoding='utf-8').write(t63)
    cur.execute("""UPDATE questions SET txt_bad=1, pickable=0, txt_reason=?
        WHERE id=13578""",
                ('题干是「第63天数轴动点判定值」的答案（解:(1)8;…）+ 第64/65天两题 + 45/46/47三题连排，未切分；本卷 seq1 已按题干/答案/第63天三段切开',))
    con.commit()
    print('已写入。复核:')
    for x in cur.execute("SELECT id, length(stem), length(analysis), has_answer, pickable, txt_bad FROM questions WHERE id IN (13577,13578)").fetchall():
        print('  ', x)
    print('未入库段存盘', tp)
con.close()
