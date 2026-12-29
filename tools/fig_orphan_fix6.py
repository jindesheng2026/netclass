# -*- coding: utf-8 -*-
"""fig_orphan 第六轮：清掉“合成图引用”造成的假阳性
这类题的题干引用的是 stem_<qid>.png / fix_<qid>.png（先前脚本生成的合成图，文件确实存在），
而 images 数组仍是原始切片名，_imgs_apply 按“数组名是否出现在文本”判 → 误报孤儿。
处理：不动图数据，仅关闭 flag（detail 记 synthetic_ref）。
"""
import sys, sqlite3, re, json, datetime

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
REF = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})】')

conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.stem, q.options, q.answer, q.analysis
                       FROM quality_flags f JOIN questions q ON q.id = f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

hit = []
for r in rows:
    text = '\n'.join([r['stem'] or '', r['options'] or '', r['answer'] or '', r['analysis'] or ''])
    refs = [m.group(1).strip() for m in REF.finditer(text)]
    if any(re.match(r'^(stem|fix)_\d+\.\w+$', x) for x in refs):
        hit.append(r['id'])

print('命中 %d 题（合成图引用假阳性）' % len(hit))
if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
for qid in hit:
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | synthetic_ref_ok' "
                 "WHERE qid=? AND flag='fig_orphan'", (qid,))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (qid, 'FIGFIX', 'fig_synthetic_ok', 'flag cleared', now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已清 %d 题 flag；剩余 fig_orphan 在池 %d' % (len(hit), left))
conn.close()