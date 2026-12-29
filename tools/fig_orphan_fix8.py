# -*- coding: utf-8 -*-
"""fig_orphan 第八轮：回补 fix5 误清（“图6所示/按图所示/图甲”等指引未识别）
做法：对 fix5 中 detail='clear' 的题，用扩展指引正则重判；命中则从 _figmark_bak 恢复 images 并补标记。
注：_figmark_bak 实际列是 (qid,rid,act,old_stem,old_images,at)，fix4/fix5 写入时按
    (qid,act,old_images,new_images,note,ts) 落库 → 原始 images 落在第 3 列(act)。
"""
import sys, json, re, os, sqlite3, datetime

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
GUIDE2 = re.compile(r'(如\s*图|按\s*图|依\s*图|用\s*图|下\s*图|上\s*图|见\s*图|图\s*中|图\s*形'
                    r'|图\s*[0-9甲乙丙丁①②③④⑤⑥]|图\s*所示|示意图|统计图|坐标图|折线图|条形图|扇形图|图案|实物图)')

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row

cli = conn.execute("""SELECT l.qid FROM q_review_log l
                      WHERE l.code='FIGFIX' AND l.action='fig_mark2' AND l.detail='clear'""").fetchall()
clear_ids = [r[0] for r in cli]
bak = {}
for r in conn.execute("SELECT qid, rid, act, old_images FROM _figmark_bak ORDER BY at DESC"):
    if r['qid'] in bak:
        continue
    if isinstance(r['rid'], int) or (isinstance(r['rid'], str) and r['rid'].isdigit()):
        continue                      # 正常（未错位）的备份行
    bak[r['qid']] = r['act']          # 错位行：act 列存的是原始 images

plan = []
for qid in clear_ids:
    row = conn.execute("SELECT stem FROM questions WHERE id=?", (qid,)).fetchone()
    if not row:
        continue
    stem = row['stem'] or ''
    g = GUIDE2.search(stem)
    if not g:
        continue
    if re.search(r'(画出示意图|按要求作图|画出|绘制|作出|补全|画一画)', stem):
        continue                      # 作图类由学生自画，配图无关
    orig = bak.get(qid)
    if not orig:
        continue
    try:
        arr = json.loads(orig)
    except Exception:
        continue
    if not arr:
        continue
    m = re.search(r'[。？?！!．.]', stem[g.start():])
    pos = g.start() + m.end() if m else len(stem)
    marks = ''.join('【IMG:%s】' % os.path.basename(a) for a in arr)
    plan.append((qid, arr, stem[:pos] + marks + stem[pos:]))

print('回补 %d 题（恢复 images 并补标记）' % len(plan))
for qid, arr, new in plan[:4]:
    print('  #%s %s' % (qid, arr))
    print('     ', new[:110].replace('\n', ' '))

if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
for qid, arr, new in plan:
    conn.execute("UPDATE questions SET stem=?, images=? WHERE id=?",
                 (new, json.dumps(arr, ensure_ascii=False), qid))
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | restored_mark' "
                 "WHERE qid=? AND flag='fig_orphan'", (qid,))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (qid, 'FIGFIX', 'fig_restore_mark', 'restored n=%d' % len(arr), now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已回补 %d 题；剩余 fig_orphan 在池 %d' % (len(plan), left))
conn.close()