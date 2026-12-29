# -*- coding: utf-8 -*-
"""R07 真正判据：尾括号 + 无选项 + 答案却是 A/B/C/D → 选项丢了（不是判断题）。
判断题的答案是 √/×/对/错。"""
import os, re, sqlite3, json
os.chdir(r'E:\jin\netclass')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db')
c.row_factory = sqlite3.Row

IMG = re.compile(u'【IMG:[^】]*】')
TAIL = re.compile(u'(（\\s*）|\\(\\s*\\)|（\\s*　\\s*）)\\s*[．.。]?\\s*$')
ABCD = re.compile(u'(?i)(^|[^A-Za-z])[ABCD]([^A-Za-z]|$)')

rows = c.execute("""SELECT id,resource_id,stem,answer,options,qtype,pickable FROM questions
                    WHERE (stem LIKE '%（）' OR stem LIKE '%()' OR stem LIKE '%（　）')
                      AND (options IS NULL OR options='' OR options='[]')""").fetchall()
print('底数', len(rows))

hit, judges, other = [], 0, 0
for r in rows:
    s = (r['stem'] or '').rstrip()
    s = re.sub(u'[．.。；;：:、\\s]+$', '', s)
    m = TAIL.search(s)
    if not m:
        continue
    head = s[:m.start()]
    if len(re.sub(u'\\s', '', IMG.sub('', head))) < 6:
        continue
    a = (r['answer'] or '').strip()
    if re.search(u'√|×|√|对|错|正确|错误|T$|F$', a) and len(a) <= 6 and not ABCD.search(a):
        judges += 1
        continue
    letters = re.findall(u'[ABCD]', a, re.I)
    if letters and len(re.sub(u'[ABCD\\s，,、;；|]', '', a, flags=re.I)) <= 2:
        hit.append(r)
    else:
        other += 1

print('判定为判断题（正常）', judges)
print('答案像 ABCD → 选项丢了', len(hit))
print('其它（答案不是单选字母）', other)
print('其中在池', sum(1 for r in hit if r['pickable']))
for r in hit[:10]:
    print(' #%d rid=%d q=%s pick=%d ans=%r tail=%s' % (r['id'], r['resource_id'], r['qtype'],
          r['pickable'], (r['answer'] or '')[:12], re.sub(u'\\s+', ' ', r['stem'])[-50:]))
