# -*- coding: utf-8 -*-
"""1) 扫：题干中段混入「第N天/第N讲」等标题的题（B2 类）
   2) #13577 截断（dry/apply）：题干截到「第63天数轴动点判定值」之前，余段存盘
"""
import os, sys, re, json, sqlite3, datetime
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRY = os.environ.get('APPLY', '0') != '1'
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

TIT = re.compile(r'(?:^|\n)\s*(第\s*\d+\s*天[^\n]{0,20}|第\s*\d+\s*讲[^\n]{0,20})')

print('=== B2 类扫描：题干中段含「第N天/第N讲」标题 ===')
rows = cur.execute("""SELECT id, resource_id, seq, length(stem) L, stem FROM questions
    WHERE stem LIKE '%第%天%' OR stem LIKE '%第%讲%'""").fetchall()
hits = []
for qid, rid, seq, L, s in rows:
    ms = list(TIT.finditer(s))
    if len(ms) >= 2 or (len(ms) == 1 and ms[0].start() > 300):
        hits.append((qid, rid, seq, L, ms[0].start(), len(ms), ms[0].group(1)[:20]))
print('命中', len(hits), '题')
for h in sorted(hits, key=lambda x: -x[3])[:15]:
    print('  id=%d 卷=%d seq=%d 长=%d 首个标题在%d 标题数=%d 「%s」' % h)

print('\n=== #13577 截断 ===')
s = cur.execute("SELECT stem FROM questions WHERE id=13577").fetchone()[0]
i = s.find('第63天数轴动点判定值')
print('标题位置', i, '原长', len(s), '图', s.count('【IMG:'))
head, tail = s[:i].strip(), s[i:].strip()
print('截后题干长', len(head), '图', head.count('【IMG:'))
print('余段长', len(tail), '图', tail.count('【IMG:'))
print('截后题干结尾:', re.sub(r'【IMG:[^】]+】', '〔图〕', head[-90:]).replace('\n', ' '))
print('余段开头:', re.sub(r'【IMG:[^】]+】', '〔图〕', tail[:90]).replace('\n', ' '))

if DRY:
    print('\n[DRY] 不写库')
else:
    bak = os.path.join(BASE, 'data', 'backup', 'D9B_13577_cut_%s.json' % datetime.datetime.now().strftime('%Y%m%d_%H%M%S'))
    json.dump({'id': 13577, 'stem_before': s, 'stem_after': head, 'tail': tail},
              open(bak, 'w', encoding='utf-8'), ensure_ascii=False)
    print('备份', bak)
    tp = os.path.join(BASE, 'data', 'export', 'D9B_31777_第63天段.txt')
    open(tp, 'w', encoding='utf-8').write(tail)
    print('余段存盘', tp)
    cur.execute("UPDATE questions SET stem=? WHERE id=13577", (head,))
    con.commit()
    print('已截断，复核长度', cur.execute("SELECT length(stem) FROM questions WHERE id=13577").fetchone()[0])
con.close()
