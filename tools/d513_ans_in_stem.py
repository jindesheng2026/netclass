# -*- coding: utf-8 -*-
"""D513 题干尾部嵌答案值（#1738869 型）——只读 dry，不写库。
命中：在池 fill/solve，answer 为纯数字，题干尾部 为/是 + 答案值 + 可选单位。
输出：id,rid,qtype,answer,stem,cut(截断后题干),unit
"""
import sqlite3, re, csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export", "d513_ans_in_stem.csv")

UNIT = r"(?:cm²|m²|cm|m|s|km|°|元|分|kg|g|%)?"
# 尾部引导词 + 数值 + 单位（句末）
PAT = re.compile(r"([为是]\s*)\d+(?:\.\d+)?\s*" + UNIT + r"[．。\s]*$")
NUM = re.compile(r"^\d+(?:\.\d+)?$")


def main():
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    rows = con.execute(
        """SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer
           FROM questions q JOIN resources r ON r.id=q.resource_id
           WHERE q.pickable=1""").fetchall()
    hit = []
    for q in rows:
        stem, ans = q[3] or "", (q[4] or "").strip()
        if not ans or not NUM.match(ans):
            continue
        if q[2] not in ("fill", "solve"):
            continue
        m = PAT.search(stem)
        if not m:
            continue
        # 提取尾部数值是否等于答案
        tail = stem[m.start():]
        tn = re.search(r"(\d+(?:\.\d+)?)", tail)
        if not tn or tn.group(1) != ans:
            continue
        cut = stem[:m.start()] + m.group(1) + "____"
        hit.append((q[0], q[1], q[2], ans, stem, cut, tail.strip()))
    con.close()

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "rid", "qtype", "answer", "stem", "cut", "tail"])
        w.writerows(hit)
    print("D513 嵌答案候选:", len(hit), "->", OUT)


if __name__ == "__main__":
    main()
