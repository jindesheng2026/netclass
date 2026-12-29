# -*- coding: utf-8 -*-
"""fig_orphan 第四轮：清理未被引用的图
D 组：题干完全不含“图”字 且 零引用  → 清空 images 数组（抽样确认为学科网广告二维码/网格噪声/下一题残余）
F 组：已有部分 【IMG:/【FIG: 引用 → 删掉数组里未被引用的多余图，保留被引用的
E 组（题干含“图”字但零引用，675 题）→ 跳过，留待补标记/人工
"""
import sys, json, os, re, sqlite3, datetime

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
REF = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})】')
TODAY = datetime.date.today().strftime('%Y%m%d')

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row

rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.options, q.answer, q.analysis, q.images
                       FROM quality_flags f JOIN questions q ON q.id = f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

plan = []
skip_e = 0
for r in rows:
    try:
        arr = json.loads(r['images'] or '[]')
    except Exception:
        arr = []
    if not arr:
        continue
    text = '\n'.join([r['stem'] or '', r['options'] or '', r['answer'] or '', r['analysis'] or ''])
    refs = {m.group(1).strip() for m in REF.finditer(text)}
    keep = [a for a in arr if os.path.basename(a) in refs]
    drop = [a for a in arr if os.path.basename(a) not in refs]
    if not drop:
        continue
    if not keep and ('图' in (r['stem'] or '')):
        skip_e += 1          # E 组：可能真需要图，跳过
        continue
    plan.append((r, keep, drop))

print('待处理 %d 题（A清空 %d / B删多余 %d），跳过 E 组 %d' % (
    len(plan), sum(1 for p in plan if not p[1]), sum(1 for p in plan if p[1]), skip_e))

if not APPLY:
    for r, keep, drop in plan[:5]:
        print('  #%s 保留%s 删%s | %s' % (r['id'], len(keep), len(drop), (r['stem'] or '')[:50].replace('\n', ' ')))
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak (
  qid INTEGER, act TEXT, old_images TEXT, new_images TEXT, note TEXT, ts TEXT)""")
now = datetime.datetime.now().isoformat(timespec='seconds')
cnt_all = cnt_keep = 0
for r, keep, drop in plan:
    new = json.dumps(keep, ensure_ascii=False)
    conn.execute("INSERT INTO _figmark_bak (qid,rid,act,old_stem,old_images,at) VALUES (?,?,?,?,?,?)",
                 (r['id'], 'drop_orphan', r['images'], new, 'drop=%d keep=%d' % (len(drop), len(keep)), now))
    conn.execute("UPDATE questions SET images=? WHERE id=?", (new, r['id']))
    if not keep:
        conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | cleared_orphan_img' "
                     "WHERE qid=? AND flag='fig_orphan'", (r['id'],))
        cnt_all += 1
    else:
        conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | keep_referenced_img' "
                     "WHERE qid=? AND flag='fig_orphan'", (r['id'],))
        cnt_keep += 1
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (r['id'], 'FIGFIX', 'fig_drop_orphan', 'keep=%d drop=%d' % (len(keep), len(drop)), now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已处理 %d 题（清空 %d / 删多余 %d）；剩余 fig_orphan 在池 %d' % (len(plan), cnt_all, cnt_keep, left))
conn.close()

