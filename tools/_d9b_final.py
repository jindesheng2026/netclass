# -*- coding: utf-8 -*-
"""最终处置（dry/apply）
 1) 18863（#13577 同构，卷31795 seq2）三段切
 2) B1：标题只在尾部(<60字) -> 去掉尾巴
 3) B2：标题在中段 -> 标脏 pickable=0
"""
import os, sys, re, json, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
TIT = re.compile(r'(?:^|\n)\s*(第\s*\d+\s*[天讲][^\n]{0,25})')
ANS = re.compile(r'(?:^|\n|。|；|;)\s*解[:：]')

# ---- 1) 18863
s = cur.execute("SELECT stem FROM questions WHERE id=18863").fetchone()[0]
ia = s.find('解:')
i63 = s.find('第63天')
head, ans, t63 = s[:ia].strip(), s[ia:i63].strip(), s[i63:].strip()
print('18863: 题干%d字/%d图 答案%d字/%d图 余段%d字/%d图' %
      (len(head), head.count('【IMG:'), len(ans), ans.count('【IMG:'), len(t63), t63.count('【IMG:')))
print('  题干尾:', re.sub(r'【IMG:[^】]+】', '〔图〕', head[-80:]).replace('\n', ' '))
print('  答案头:', re.sub(r'【IMG:[^】]+】', '〔图〕', ans[:70]).replace('\n', ' '))

# ---- 2/3) B 类细分
rows = cur.execute("""SELECT id, resource_id, seq, stem FROM questions
   WHERE (stem LIKE '%第%天%' OR stem LIKE '%第%讲%') AND id NOT IN (13577,13578,18863)""").fetchall()
B1, B2 = [], []
BAD = re.compile(r'[？?。！!，,]')
for qid, rid, seq, t in rows:
    m = TIT.search(t)
    if not m:
        continue
    g = m.group(1).strip()
    # 标题里带问号/句号/逗号的，是正文句子（如「第 100 天时它在哪个站？」），不是汇编标题
    if BAD.search(g) or len(g) > 22:
        continue
    p = m.start()
    if len(t) - p < 60:
        B1.append((qid, rid, seq, len(t), p, g[:20]))
    elif p >= 200:
        B2.append((qid, rid, seq, len(t), p, g[:20]))
print('\nB1 尾标题（去尾）%d 条，B2 中段标题（标脏）%d 条' % (len(B1), len(B2)))
for x in B1[:8]:
    print('  B1 id=%d 卷=%d seq=%d 长=%d 标题在%d「%s」' % x)
for x in B2[:8]:
    print('  B2 id=%d 卷=%d seq=%d 长=%d 标题在%d「%s」' % x)

if DRY:
    print('\n[DRY]')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_final_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    snap = []
    for qid in [18863] + [x[0] for x in B1] + [x[0] for x in B2]:
        r = cur.execute("SELECT stem, analysis, pickable, txt_bad FROM questions WHERE id=?", (qid,)).fetchone()
        snap.append({'id': qid, 'before': {'stem': r[0], 'analysis': r[1], 'pickable': r[2], 'txt_bad': r[3]}})
    json.dump(snap, open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak, len(snap))
    cur.execute("UPDATE questions SET stem=?, analysis=? WHERE id=18863", (head, ans))
    od = os.path.join(BASE, 'data', 'export', 'D9B_截断余段')
    os.makedirs(od, exist_ok=True)
    open(os.path.join(od, '18863_rid31795_seq2_第63天.txt'), 'w', encoding='utf-8').write(t63)
    for x in B1:
        qid, p = x[0], x[4]
        t = cur.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
        cur.execute("UPDATE questions SET stem=? WHERE id=?", (t[:p].strip(), qid))
    if B2:
        cur.execute("""UPDATE questions SET txt_bad=1, pickable=0, txt_reason=?
           WHERE id IN (%s)""" % ','.join(map(str, [x[0] for x in B2])),
                    ('题干中段混入「第N天/第N讲」汇编标题，一块里连排多题，未切分',))
    con.commit()
    print('已写入：18863 三段切；B1 去尾 %d；B2 标脏 %d' % (len(B1), len(B2)))
    for x in cur.execute("SELECT id, length(stem), length(analysis), pickable, txt_bad FROM questions WHERE id=18863").fetchall():
        print('  18863 ->', x)
con.close()
