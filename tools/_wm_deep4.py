# -*- coding: utf-8 -*-
"""清除「更多资料扫码关注」「第X页（共X页）」「严禁抄袭本资料解析到别的系列」

用法: python _wm_deep4.py dry|run
注意：作文要求里的「严禁抄袭；④文中不得出现…」是正常题干，不得删。
"""
import os, re, sys, json, time, sqlite3

APP = r"E:\jin\netclass"
BAK = os.path.join(APP, "data", "backup")
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()

PAT = [
    re.compile(r'[ \t\n]*更多资料扫码关注[ \t]*'),
    re.compile(r'[ \t\n]*第\s*\d+\s*页\s*[（(]\s*共\s*\d+\s*页\s*[)）][ \t]*'),
    re.compile(r'[ \t\n]*严禁抄袭本资料解析到别的系列[ \t]*'),
]

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
con.row_factory = sqlite3.Row

todo = []
for row in con.execute("select id, resource_id, stem, answer, analysis from questions "
                       "where stem like '%扫码关注%' or answer like '%扫码关注%' "
                       "or analysis like '%扫码关注%' or stem like '%页（共%' "
                       "or answer like '%页（共%' or analysis like '%页（共%' "
                       "or stem like '%严禁抄袭本资料%' or answer like '%严禁抄袭本资料%' "
                       "or analysis like '%严禁抄袭本资料%'"):
    upd, n, matched = {}, 0, []
    for f in ('stem', 'answer', 'analysis'):
        t = row[f]
        if not t:
            continue
        t2, nn = t, 0
        for rx in PAT:
            for m in rx.finditer(t2):
                matched.append(m.group(0).strip())
            t2, k = rx.subn('', t2)
            nn += k
        if nn:
            t2 = re.sub(r'[ \t]{2,}', ' ', t2)
            t2 = re.sub(r'\n{3,}', '\n\n', t2).strip()
            upd[f] = t2
            n += nn
    if upd and n:
        todo.append((row['id'], row['resource_id'], upd, n, matched,
                     {k: row[k] for k in upd}))

print("命中 %d 题 / 删 %d 处" % (len(todo), sum(t[3] for t in todo)))
for qid, rid, upd, n, matched, old in todo[:20]:
    print("#%s 卷%s 删%d -> %s" % (qid, rid, n, matched))

if MODE == 'dry':
    print("\n[dry] 未写库")
    raise SystemExit

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(BAK, "_wm_deep4_%s.jsonl" % stamp)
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
