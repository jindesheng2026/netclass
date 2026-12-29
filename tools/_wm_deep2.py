# -*- coding: utf-8 -*-
"""清除「关注公众号【XX】获取更多…资料」类页脚水印（严格版）

用法: python _wm_deep2.py dry|run
硬条件：必须同时出现「关注…公众号」和「获取更多/获取…资料」，或「更多资料…关注公众号」。
只删匹配串本身。
"""
import os, re, sys, json, time, sqlite3

APP = r"E:\jin\netclass"
BAK = os.path.join(APP, "data", "backup")
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()

PAT = [
    re.compile(r'[ \t\n]*关注[微]?信?公众号[^\n。！!]{0,25}?获取更多[^\n。！!]{0,15}[！!。]?'),
    re.compile(r'[ \t\n]*关注[微]?信?公众号[^\n。！!]{0,25}?获取[^\n。！!]{0,6}?(?:备考)?资料[！!。]?'),
    re.compile(r'[ \t\n]*更多[^\n。！!]{0,8}?资料[，,]?请关注[微]?信?公众号[^\n。！!]{0,25}[！!。]?'),
]

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
con.row_factory = sqlite3.Row

todo = []
for row in con.execute("select id, resource_id, stem, answer, analysis from questions "
                       "where stem like '%公众号%' or answer like '%公众号%' "
                       "or analysis like '%公众号%'"):
    upd, n, matched = {}, 0, []
    for f in ('stem', 'answer', 'analysis'):
        t = row[f]
        if not t or '公众号' not in t:
            continue
        t2 = t
        for rx in PAT:
            for m in rx.finditer(t2):
                matched.append(m.group(0).strip())
            t2, k = rx.subn('', t2)
            n += k
        if n:
            t2 = re.sub(r'[ \t]{2,}', ' ', t2)
            t2 = re.sub(r'\n{3,}', '\n\n', t2).strip()
            upd[f] = t2
    if upd and n:
        todo.append((row['id'], row['resource_id'], upd, n, matched,
                     {k: row[k] for k in upd}))

print("命中 %d 题 / 删 %d 处" % (len(todo), sum(t[3] for t in todo)))
for qid, rid, upd, n, matched, old in todo[:15]:
    print("\n#%s 卷%s 删%d  ->  %s" % (qid, rid, n, matched))

if MODE == 'dry':
    print("\n[dry] 未写库")
    raise SystemExit

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(BAK, "_wm_deep2_%s.jsonl" % stamp)
with open(bak, 'w', encoding='utf-8') as fh:
    for qid, rid, upd, n, matched, old in todo:
        fh.write(json.dumps({'id': qid, 'rid': rid, 'before': old, 'cut': matched},
                            ensure_ascii=False) + '\n')
print("备份 ->", bak)

for qid, rid, upd, n, matched, old in todo:
    sets = ', '.join('%s=?' % k for k in upd)
    con.execute("update questions set %s where id=?" % sets, list(upd.values()) + [qid])
con.commit()
print("已写库 %d 题" % len(todo))
con.close()
