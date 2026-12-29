# -*- coding: utf-8 -*-
import sqlite3, re, unicodedata
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")

def fix(s):
    if not s:
        return s
    # 数学斜体区字符被重复抽两次：𝑥𝑥 → 𝑥
    s = re.sub(r'([\U0001D400-\U0001D7FF])\1+', r'\1', s)
    # 数学斜体字母 → ASCII（只动这一段，全角标点/中文不碰）
    return ''.join(unicodedata.normalize('NFKC', ch) if 0x1D400 <= ord(ch) <= 0x1D7FF else ch
                   for ch in s)

rows = c.execute("select id,stem,answer,analysis from questions where pickable=1 and (stem like ? or stem like ? or answer like ? or analysis like ?)",
                 ("%𝑥𝑥%", "%𝑐𝑐%", "%𝑥𝑥%", "%𝑥𝑥%")).fetchall()
n = 0
for qid, stem, ans, ana in rows:
    ns, na, nb = fix(stem), fix(ans), fix(ana)
    if (ns, na, nb) != (stem, ans, ana):
        c.execute("update questions set stem=?,answer=?,analysis=? where id=?", (ns, na, nb, qid))
        n += 1
c.commit()
print("字符修复题数", n, "（候选", len(rows), "）")
print("seq12 现在:", repr(c.execute("select stem from questions where id=1287180").fetchone()[0]))
