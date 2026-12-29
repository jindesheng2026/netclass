# -*- coding: utf-8 -*-
"""158 份 .doc 老格式：直接扫字节里的 UTF-16LE 答案标记（不依赖 Word）"""
import sys, os, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT r.id, r.name, r.path, r.ext, COUNT(q.id) AS n
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中'
                    AND q.sub IN ('工艺流程','科普阅读') AND q.has_answer=0
                    AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''
                    AND COALESCE(r.quality,0)>=45 AND lower(r.ext)='.doc'
                    GROUP BY r.id ORDER BY n DESC""").fetchall()
print("待判 .doc:", len(rows))
pats = [k.encode("utf-16-le") for k in ("【答案】", "参考答案", "答案与解析", "【详解】")]
st = collections.Counter(); hit = []; miss = []
for r in rows:
    p = r["path"]
    if not os.path.exists(p):
        st["文件缺失"] += 1; continue
    try:
        b = open(p, "rb").read()
        cnt = sum(b.count(x) for x in pats)
        if cnt:
            st["有答案标记"] += 1; hit.append((r["id"], r["n"], cnt, r["name"]))
        else:
            st["无答案标记"] += 1; miss.append((r["id"], r["n"], r["name"]))
    except Exception as e:
        st["读取失败"] += 1
print("判定:", dict(st))
print(f"\n有答案标记 {len(hit)} 份，可补 {sum(x[1] for x in hit)} 条：")
for i, n, cnt, nm in hit[:15]:
    print(f"   {i} [{n}条 标记{cnt}处] {nm[:50]}")
print(f"\n无答案标记 {len(miss)} 份：")
for i, n, nm in miss[:8]:
    print(f"   {i} [{n}条] {nm[:50]}")
