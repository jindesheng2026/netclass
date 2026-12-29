# -*- coding: utf-8 -*-
"""B2 类（题干中段混入「第N天/第N讲」标题）统一处置：截断 / 标脏（dry/apply）"""
import os, sys, re, json, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

TIT = re.compile(r'(?:^|\n)\s*(第\s*\d+\s*天[^\n]{0,25}|第\s*\d+\s*讲[^\n]{0,25})')
rows = cur.execute("""SELECT id, resource_id, seq, stem FROM questions
    WHERE (stem LIKE '%第%天%' OR stem LIKE '%第%讲%') AND id <> 13577""").fetchall()

cut, mark, keep = [], [], []
for qid, rid, seq, s in rows:
    m = TIT.search(s)
    if not m:
        continue
    p = m.start() + (1 if s[m.start()] == '\n' else 0)
    tail_len = len(s) - p
    if p >= 200 and tail_len >= 20:
        cut.append((qid, rid, seq, len(s), p, tail_len, m.group(1).strip()[:24]))
    elif p >= 200:
        cut.append((qid, rid, seq, len(s), p, tail_len, m.group(1).strip()[:24]))  # 尾巴短也截
    elif tail_len >= 20:
        mark.append((qid, rid, seq, len(s), p, m.group(1).strip()[:24]))
    else:
        keep.append((qid, rid, seq, len(s), p))

print('截断 %d / 标脏 %d / 放过 %d' % (len(cut), len(mark), len(keep)))
print('\n--- 截断样本（题干前段+截点） ---')
for c in cut[:8]:
    s = cur.execute("SELECT stem FROM questions WHERE id=?", (c[0],)).fetchone()[0]
    print('\nid=%d 卷=%d seq=%d 长=%d 截点=%d 余=%d 「%s」' % c)
    print('   截后结尾:', re.sub(r'【IMG:[^】]+】', '〔图〕', s[:c[4]][-100:]).strip().replace('\n', ' '))
print('\n--- 标脏样本 ---')
for c in mark[:6]:
    s = cur.execute("SELECT stem FROM questions WHERE id=?", (c[0],)).fetchone()[0]
    print('\nid=%d 卷=%d seq=%d 长=%d 标题在%d 「%s」' % c)
    print('   开头:', re.sub(r'【IMG:[^】]+】', '〔图〕', s[:110]).replace('\n', ' '))

if DRY:
    print('\n[DRY]')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_B2_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    snap = []
    for c in cut:
        s = cur.execute("SELECT stem, pickable, txt_bad FROM questions WHERE id=?", (c[0],)).fetchone()
        snap.append({'id': c[0], 'before': {'stem': s[0], 'pickable': s[1], 'txt_bad': s[2]}})
    json.dump(snap, open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak, len(snap))
    outdir = os.path.join(BASE, 'data', 'export', 'D9B_截断余段')
    os.makedirs(outdir, exist_ok=True)
    for c in cut:
        qid, rid, seq, L, p = c[0], c[1], c[2], c[3], c[4]
        s = cur.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()[0]
        head, tail = s[:p].strip(), s[p:].strip()
        with open(os.path.join(outdir, '%d_rid%d_seq%d.txt' % (qid, rid, seq)), 'w', encoding='utf-8') as f:
            f.write(tail)
        cur.execute("UPDATE questions SET stem=? WHERE id=?", (head, qid))
    ids_m = [c[0] for c in mark]
    if ids_m:
        cur.execute("""UPDATE questions SET txt_bad=1, pickable=0,
           txt_reason='题干以「第N天/第N讲」标题开头，整段是汇编内容，无题目主干' WHERE id IN (%s)""" % ','.join(map(str, ids_m)))
    con.commit()
    print('已写入：截断 %d（余段存 %s），标脏 %d' % (len(cut), outdir, len(ids_m)))
con.close()
