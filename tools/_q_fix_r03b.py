# -*- coding: utf-8 -*-
"""R03 题型判错 —— 只改「题干没有填空位 + 以问句结尾 + 答案是一整段过程」这一类（dry 默认）

为什么只改这一类：
  fill 是自动判分题型，答案必须是短的确定值。答案是一段解题过程时，学员永远填不出，
  自动判分必错；改成 solve（主观题，老师判）才对。
  有填空线的、题干不是问句的，答案长多半是多小问填空，改了反把能自动判分的题变主观，不动。

用法：
  python tools\\_q_fix_r03b.py          # dry run，打印全部
  python tools\\_q_fix_r03b.py --run    # 写库，备份 _r03_bak_日期
"""
import sqlite3, re, sys, time

DB = r'E:\jin\netclass\data\app.db'
DRY = '--run' not in sys.argv
TAG = time.strftime('%Y%m%d')

BLANK = re.compile(u'（\\s*）|\\(\\s*\\)|＿+|____|___')
PROC = re.compile(u'解：|答：|故答案为|证明：|分析：')
QEND = re.compile(u'求[^。？?]{0,30}[？?。]|证明[^。]{0,30}。|计算[^。]{0,30}。|说明理由|写出[^。]{0,20}')
# 答案里出现「…是： 。」「答案： 。」这种空档，说明公式全在图片里、文字层只剩模板词，
# 这种题改题型没用（改了也是空答案），交给「答案缺公式」那一类处理。
HOLE = re.compile(u'：\\s*。|：\\s*（?\\s*）?\\s*。|答案\\s*：\\s*。')
# 答案里混进整卷栏目词：说明 answer 抓的是整页答案，不是本题的 → 不属题型问题，不动
PAGEWORD = re.compile(u'我会判|我会选|我会算|我会填|火眼金睛|用心分析|动脑思考|看准题目|快乐填空')

c = sqlite3.connect(DB, timeout=180)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,qtype,stem,answer FROM questions WHERE qtype IN ('fill','judge') "
                 "AND has_answer=1 AND LENGTH(answer)>18").fetchall()

hits = []
for r in rows:
    s, a = r['stem'] or '', r['answer'] or ''
    if not PROC.search(a):
        continue
    if BLANK.search(s):
        continue
    if not QEND.search(s.strip()[-60:]):
        continue
    if HOLE.search(a):
        continue
    if PAGEWORD.search(a):
        continue
    hits.append(r)

print('判定应改 solve：%d 题' % len(hits))
for r in hits:
    print('\n#%-8d %s rid=%d\n  题: %s\n  答: %s' % (r['id'], r['qtype'], r['resource_id'],
                                               (r['stem'] or '').replace('\n', ' ')[:96],
                                               (r['answer'] or '').replace('\n', ' ⏎ ')[:96]))

if DRY:
    print('\ndry run，未写库。')
    c.close()
    sys.exit(0)

c.execute("""CREATE TABLE IF NOT EXISTS _r03_bak_%s(
    id INTEGER PRIMARY KEY, qid INTEGER, rid INTEGER, old_qtype TEXT, new_qtype TEXT, backup_at TEXT)""" % TAG)
now = time.strftime('%Y-%m-%d %H:%M:%S')
for r in hits:
    c.execute('INSERT INTO _r03_bak_%s(qid,rid,old_qtype,new_qtype,backup_at) VALUES(?,?,?,?,?)' % TAG,
              (r['id'], r['resource_id'], r['qtype'], 'solve', now))
    c.execute("UPDATE questions SET qtype='solve' WHERE id=?", (r['id'],))
c.commit()
print('已改 %d 题 fill→solve；备份 _r03_bak_%s' % (len(hits), TAG))
c.close()
