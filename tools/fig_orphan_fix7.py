# -*- coding: utf-8 -*-
"""fig_orphan 第七轮：清掉“引用名与数组名不一致但图确实存在”的假阳性
现象：题干引用 pNNN_p15_2.png（存在），images 数组存同卷瘦身副本 pNNN_x15_2_54.png，
      _imgs_apply 判“数组名未出现在文本” → 误报孤儿。图本身可正常渲染。
处理：引用文件全部存在 → 仅关闭 flag（detail 记 ref_exists_ok），不动图数据。
"""
import sys, sqlite3, re, json, os, datetime

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
REF = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})】')

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.options, q.answer, q.analysis
                       FROM quality_flags f JOIN questions q ON q.id = f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

hit, bad = [], []
for r in rows:
    text = '\n'.join([r['stem'] or '', r['options'] or '', r['answer'] or '', r['analysis'] or ''])
    names = [m.group(1).strip() for m in REF.finditer(text)]
    if not names:
        bad.append(r['id'])
        continue
    allok = all(os.path.exists(os.path.join(MEDIA, str(r['resource_id']), os.path.basename(n))) for n in names)
    (hit if allok else bad).append(r['id'])

print('可清flag %d 题（引用文件均在）；仍存疑 %d 题' % (len(hit), len(bad)))
if bad:
    print('  存疑ID样例:', bad[:10])
if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
for qid in hit:
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | ref_exists_ok' "
                 "WHERE qid=? AND flag='fig_orphan'", (qid,))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (qid, 'FIGFIX', 'fig_ref_ok', 'flag cleared', now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已清 %d 题；剩余 fig_orphan 在池 %d' % (len(hit), left))
conn.close()