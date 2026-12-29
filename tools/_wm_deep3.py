# -*- coding: utf-8 -*-
"""清除「关注【深圳初中生】公众号，获取更多中考升学信息！」类页脚水印（第三种形态）

用法: python _wm_deep3.py dry|run
"""
import os, re, sys, json, time, sqlite3

APP = r"E:\jin\netclass"
BAK = os.path.join(APP, "data", "backup")
MODE = (sys.argv[1] if len(sys.argv) > 1 else 'dry').lower()

PAT = [
    # 关注【深圳初中生】公众号，获取更多中考升学信息！
    # 关键：只有「获取更多」才继续吃字，单独「获取」立即停，避免吞掉后接的正文
    re.compile(r'[ \t\n]*关注\s*[【\[@]?深圳初中生[】\]]?\s*(?:公\s*众\s*号)?[，,、]?\s*'
               r'(?:获取更多[^。！!\n]{0,12}|获取)?[！!。]?'),
    # 关注微信公众号@深圳初中生获取更多初中资料 / 关注公众号【深圳初中生】
    re.compile(r'[ \t\n]*关注\s*[微]?\s*信?\s*公\s*众\s*号\s*[【\[@]?\s*深圳初中生\s*[】\]]?\s*'
               r'(?:获取更多[^。！!\n]{0,12}|获取)?[！!。]?'),
    # 残留的 @深圳初中生 / 深圳初中生公众号
    re.compile(r'[ \t\n]*@?深圳初中生(?:公众号)?[，,]?'),
    # 捷思课堂
    re.compile(r'[ \t\n]*(?:关注[微]?信?公众号[“"]?)?捷思课堂[”"]?[，,]?'),
]

con = sqlite3.connect(os.path.join(APP, "data", "app.db"))
con.row_factory = sqlite3.Row

todo = []
for row in con.execute("select id, resource_id, stem, answer, analysis from questions "
                       "where stem like '%深圳初中生%' or answer like '%深圳初中生%' "
                       "or analysis like '%深圳初中生%' or stem like '%捷思课堂%' "
                       "or answer like '%捷思课堂%' or analysis like '%捷思课堂%'"):
    upd, n, matched = {}, 0, []
    for f in ('stem', 'answer', 'analysis'):
        t = row[f]
        if not t or ('深圳初中生' not in t and '捷思课堂' not in t):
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
bad = [t for t in todo if any('深圳初中生' in v or '捷思课堂' in v for v in t[2].values())]
print("仍有残留的题 %d" % len(bad))
for qid, rid, upd, n, matched, old in todo[:20]:
    print("\n#%s 卷%s 删%d -> %s" % (qid, rid, n, matched))

if MODE == 'dry':
    print("\n[dry] 未写库")
    raise SystemExit

stamp = time.strftime('%Y%m%d_%H%M%S')
bak = os.path.join(BAK, "_wm_deep3_%s.jsonl" % stamp)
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
