# -*- coding: utf-8 -*-
"""清除「公众号【深学汇】整理…加王老师微信」类固定页脚水印

用法: python _wm_deep.py dry|run
只删固定串本身及其紧邻的空白，不碰题目内容。
"""
import os, re, sys, json, time, sqlite3

APP = r"E:\jin\netclass"
BAK = os.path.join(APP, "data", "backup")
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()

# 固定水印：机构名 + 整理 + 引导语 + 联系方式（各段都可能被换行/空格切断）
WATERMARK = re.compile(
    r'[ \t\n]*公众号\s*【[^】]{1,12}】\s*整理[，,、]?\s*'
    r'(?:想了解更多[^，,。]{0,40}[，,]?)?\s*'
    r'(?:和?试卷资料[，,]?)?\s*'
    r'(?:可以加?[^：:，,\n]{0,10}[:：]?)?'
)
# 单独出现的「公众号【xx】整理」
WATERMARK2 = re.compile(r'[ \t\n]*公众号\s*【[^】]{1,12}】\s*整理[，,、]?[ \t\n]*')

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
con.row_factory = sqlite3.Row

todo = []
for row in con.execute("select id, resource_id, stem, answer, analysis from questions "
                       "where stem like '%公众号%' or answer like '%公众号%' "
                       "or analysis like '%公众号%'"):
    upd = {}
    n = 0
    for f in ('stem', 'answer', 'analysis'):
        t = row[f]
        if not t or '公众号' not in t:
            continue
        t2, k = WATERMARK.subn('', t)
        if k == 0:
            t2, k = WATERMARK2.subn('', t2)
        if k:
            t2 = re.sub(r'[ \t]{2,}', ' ', t2)
            t2 = re.sub(r'\n{3,}', '\n\n', t2).strip()
            upd[f] = t2
            n += k
    if upd:
        todo.append((row['id'], row['resource_id'], upd, n,
                     {k: row[k] for k in upd}))

print("命中 %d 题 / 删 %d 处水印" % (len(todo), sum(t[3] for t in todo)))
for qid, rid, upd, n, old in todo[:8]:
    print("\n#%s 卷%s 删%d %s" % (qid, rid, n, list(upd)))
    for k, v in upd.items():
        print("   %s 前: ...%s" % (k, old[k][-110:].replace('\n', ' ')))
        print("   %s 后: ...%s" % (k, v[-110:].replace('\n', ' ')))

if MODE == 'dry':
    print("\n[dry] 未写库")
    raise SystemExit

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(BAK, "_wm_deep_%s.jsonl" % stamp)
with open(bak, 'w', encoding='utf-8') as fh:
    for qid, rid, upd, n, old in todo:
        fh.write(json.dumps({'id': qid, 'rid': rid, 'before': old}, ensure_ascii=False) + '\n')
print("备份 ->", bak)

for qid, rid, upd, n, old in todo:
    sets = ', '.join('%s=?' % k for k in upd)
    con.execute("update questions set %s where id=?" % sets, list(upd.values()) + [qid])
con.commit()
print("已写库 %d 题" % len(todo))
con.close()
