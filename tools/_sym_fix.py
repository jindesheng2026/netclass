# -*- coding: utf-8 -*-
"""按 PDF 字体确认后修符号误码（¹→≠, £→≤, ¥→≥）
规则：某卷某字符在 PDF 里「全部属于 Symbol 字体」才全卷替换；有混合则跳过并列清单
用法：python _sym_fix.py [--write]
"""
import os, re, sys, json, time, datetime, sqlite3, collections
os.chdir(r"E:\jin\netclass")
import pymupdf as fitz
WRITE = "--write" in sys.argv
MAP = {"¹": "≠", "£": "≤", "¥": "≥"}
CHARS = tuple(MAP)

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id, q.resource_id, r.subject, q.stem, q.answer, q.analysis FROM questions q
                    JOIN resources r ON r.id=q.resource_id""").fetchall()
by_rid = collections.defaultdict(list)
cnt_lib = collections.Counter()
for r in rows:
    t = (r["stem"] or "") + (r["answer"] or "") + (r["analysis"] or "")
    hit = {ch: t.count(ch) for ch in CHARS if ch in t}
    if hit:
        by_rid[r["resource_id"]].append({"id": r["id"], "subj": r["subject"], "stem": r["stem"],
                                         "answer": r["answer"], "analysis": r["analysis"], "n": hit})
for v in by_rid.values():
    for x in v:
        for ch, n in x["n"].items():
            cnt_lib[ch] += n
print("库里字符量:", dict(cnt_lib), "涉及卷", len(by_rid))

# 逐卷扫 PDF 字体
font_stat = {}   # rid -> {ch: {"sym": n, "other": n, "fonts": set()}}
t0 = time.time()
done = 0
for rid in list(by_rid.keys()):
    res = c.execute("SELECT path FROM resources WHERE id=?", (rid,)).fetchone()
    st = {ch: {"sym": 0, "other": 0, "fonts": set()} for ch in CHARS}
    if not res or not os.path.exists(res["path"]):
        font_stat[rid] = st
        continue
    try:
        doc = fitz.open(res["path"])
    except Exception:
        font_stat[rid] = st
        continue
    try:
        for page in doc:
            for b in page.get_text("dict")["blocks"]:
                if b["type"] != 0:
                    continue
                for l in b["lines"]:
                    for s in l["spans"]:
                        for ch in CHARS:
                            if ch in s["text"]:
                                is_sym = s["font"].replace(" ", "").lower().startswith("symbol")
                                st[ch]["sym" if is_sym else "other"] += s["text"].count(ch)
                                if not is_sym:
                                    st[ch]["fonts"].add(s["font"][:14])
    except Exception:
        pass
    finally:
        doc.close()
    font_stat[rid] = st
    done += 1
    if done % 100 == 0:
        print("  ...%d/%d 卷  %.0fs" % (done, len(by_rid), time.time() - t0), flush=True)
print("扫完 %.0fs" % (time.time() - t0))

# 决策
changes, skipped = [], []
for rid, items in by_rid.items():
    st = font_stat.get(rid, {})
    for ch in CHARS:
        if not any(ch in x["n"] for x in items):
            continue
        s = st.get(ch, {"sym": 0, "other": 0, "fonts": set()})
        if s["sym"] > 0 and s["other"] == 0:
            changes.append({"rid": rid, "ch": ch, "to": MAP[ch]})
        elif s["sym"] == 0:
            skipped.append({"rid": rid, "ch": ch, "why": "PDF 里不是 Symbol 字体（%s）" % ",".join(sorted(s["fonts"]) or ["无"]), "n": s["other"]})
        else:
            skipped.append({"rid": rid, "ch": ch, "why": "混合：Symbol %d / 其他 %d（%s）" % (s["sym"], s["other"], ",".join(sorted(s["fonts"])))})
print("可修 卷×字符:", len(changes), " 跳过:", len(skipped), collections.Counter(x["why"][:12] for x in skipped).most_common(5))
json.dump({"changes": changes, "skipped": skipped, "font_stat": {str(k): {c2: {"sym": v2["sym"], "other": v2["other"], "fonts": sorted(v2["fonts"])} for c2, v2 in v.items()} for k, v in font_stat.items()}},
          open(r"data\_sym_fix.json", "w", encoding="utf-8"), ensure_ascii=False)

# 写入
if WRITE and changes:
    write_rows = []
    for ch_obj in changes:
        rid, ch, to = ch_obj["rid"], ch_obj["ch"], ch_obj["to"]
        for x in by_rid[rid]:
            for f in ("stem", "answer", "analysis"):
                v = x[f]
                if v and ch in v:
                    write_rows.append({"qid": x["id"], "rid": rid, "field": f, "old": v, "new": v.replace(ch, to), "ch": ch})
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(write_rows, open(r"data\backup\符号修正_%s.json" % ts, "w", encoding="utf-8"), ensure_ascii=False)
    with c:
        for w in write_rows:
            c.execute("UPDATE questions SET %s=? WHERE id=?" % w["field"], (w["new"], w["qid"]))
    print("写库字段", len(write_rows), "备份 符号修正_%s.json" % ts)
    st2 = collections.Counter(w["ch"] for w in write_rows)
    print("按字符:", dict(st2), "题数", len({w["qid"] for w in write_rows}))
