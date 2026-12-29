# -*- coding: utf-8 -*-
"""53644 缺答案 21 条的处置：
  A 组（4 条）：解析里明写结论且题干完好 → 回填答案，放回组卷池
  B 组（10 条）：题干分式/方程组粘连（公式图丢失）→ 不补答案，标 txt_bad=1
  C 组（7 条）：解析自相矛盾或截断 → 不补，维持「待补答案」
默认 dry，--apply 写库。
"""
import sqlite3, json, os, sys, time

ROOT = r'E:\jin\netclass'
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row

# seq → (处置, 答案, 原因)
PLAN = {
    51:  ('fill', '6', '解析「原式＝6」；6/5×(-2/3)+6/5×(17/3)=6，且与 53640 答案卷一致'),
    126: ('fill', '3/4', '解析「=-9+3/4+9=3/4」算式完整'),
    207: ('fill', '-6', '解析「原式＝－6」；(-6/5)×(-2/3)+(-6/5)×(17/3)=-6，与答案卷一致'),
    238: ('fill', '6', '与 seq51 同题干，解析「原式＝6」，与答案卷一致'),
    53:  ('hold', '', '同题干 seq240 解析为 -1/2、本条解析为 -1/1（分母认成 1），两条矛盾'),
    61:  ('hold', '', '解析 -1/2 与算式不符（(1.5)^3×2/9=0.75，9-0.75-9=-0.75），不可采'),
    220: ('hold', '', '同题干 seq271 解析 -35.93，本条 -35.3，两条矛盾；算式正确值 -35.93'),
    240: ('hold', '', '同题干 seq53 解析 -1/1，两条矛盾'),
    271: ('hold', '', '与 seq220 矛盾'),
    478: ('hold', '', '解析被截断（「b＝^22代入」），代入过程缺失'),
    494: ('hold', '', '解析只到「=-ab^2+4」，未写代入结果'),
    631: ('bad', '', '题干「0.4x＋0.90.03x＋0.02x－5」分式丢行（分子分母粘连），题面已不成立'),
    632: ('bad', '', '同上，与 631 同题干'),
    633: ('bad', '', '题干「0.4x＋0.90.1x－0.50.03＋0.02x」分式丢行'),
    634: ('bad', '', '同上，与 633 同题干'),
    642: ('bad', '', '题干「0.2x＋0.450.015＋0.01x」分式丢行'),
    643: ('bad', '', '同上，与 642 同题干'),
    671: ('bad', '', '题干「3x－1.14x－0.20.16－0.7x」分式丢行'),
    672: ('bad', '', '同上，与 671 同题干'),
    859: ('bad', '', '题干「1995x＋1997y＝5989」二元方程组只留一行，另一式丢失'),
    860: ('bad', '', '同上，与 859 同题干'),
}

rows = {r['seq']: r for r in con.execute(
    'SELECT id,seq,stem,answer,pickable FROM questions WHERE resource_id=53644')}
missing = {(r['seq']) for r in con.execute(
    'SELECT seq FROM questions WHERE resource_id=53644') if True}
miss = [s for s, r in rows.items() if not (r['answer'] or '').strip()]
print('当前缺答案', len(miss), miss)
extra = [s for s in PLAN if s not in miss]
print('计划外的 seq', extra)

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(ROOT, 'data', 'backup', '卷53644_缺答案21条_%s.json' % stamp)
os.makedirs(os.path.dirname(bak), exist_ok=True)
json.dump([dict(id=rows[s]['id'], seq=s, answer=rows[s]['answer'], pickable=rows[s]['pickable'])
           for s in miss], open(bak, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('备份 →', bak)

from collections import Counter
print('处置分布', Counter(PLAN[s][0] for s in miss if s in PLAN))

apply = '--apply' in sys.argv
if apply:
    for s in miss:
        kind, ans, why = PLAN.get(s, ('hold', '', '未分类'))
        qid = rows[s]['id']
        if kind == 'fill':
            con.execute('UPDATE questions SET answer=? WHERE id=?', (ans, qid))
            # 答案补上后放回组卷池
            con.execute('UPDATE questions SET pickable=1 WHERE id=?', (qid,))
            con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,source,active)
                           VALUES(?,53644,'ans_refilled',1,?, 'D257',1)
                           ON CONFLICT(qid,flag) DO UPDATE SET detail=excluded.detail, active=1""",
                        (qid, why))
        elif kind == 'bad':
            con.execute('UPDATE questions SET pickable=0 WHERE id=?', (qid,))
            con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,source,active)
                           VALUES(?,53644,'txt_bad',2,?, 'D257',1)
                           ON CONFLICT(qid,flag) DO UPDATE SET detail=excluded.detail, active=1""",
                        (qid, why))
        else:
            # 答案拿不准 → 先摘池，避免学生抽到无答案题
            con.execute('UPDATE questions SET pickable=0 WHERE id=?', (qid,))
            con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,source,active)
                           VALUES(?,53644,'ans_unconfirmed',1,?, 'D257',1)
                           ON CONFLICT(qid,flag) DO UPDATE SET detail=excluded.detail, active=1""",
                        (qid, why))
    con.commit()
    print('已写库')
    for s in miss:
        r = con.execute('SELECT answer,pickable FROM questions WHERE id=?', (rows[s]['id'],)).fetchone()
        print('  seq%-4d %-6s answer=%-8r pickable=%d' % (s, PLAN[s][0], r['answer'], r['pickable']))
else:
    for s in miss:
        print('  seq%-4d %-6s %-10r %s' % (s, PLAN[s][0], PLAN[s][1], PLAN[s][2][:60]))
