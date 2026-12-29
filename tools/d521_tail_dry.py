# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id rid,q.qtype,q.stem,q.answer
  FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.active=1 AND f.flag='tail_relic_clean' AND q.pickable=1 ORDER BY q.id""").fetchall()

RESID=re.compile(u"选考题|共\s*45\s*分|答题卡|装订线|密封线|准考证|姓名\s*班级|模拟考试|（本题满分|（\s*\d+\s*分）|【\s*(?:知识点|难度|解析|答案|考点)\s*】|解析版|汇编|易错题|专题\s*\d")
GARB=re.compile(u"[æçöüèéàâîï]")
IMG=re.compile(u"【IMG:[^】]*】")
def nz(s): return re.sub(r"\s","",IMG.sub("",s or ""))

clean,stemlike,badbody,shell=[],[],[],[]
for r in rows:
    b=r["answer"] or ""; a=nz(b); ss=nz(r["stem"])
    han=len(re.findall(u"[一-龥]",b))
    if not a: shell.append(r); continue
    pref=0
    for k in range(min(12,len(a),len(ss))):
        if a[k]==ss[k]: pref+=1
    sim=pref/max(1,min(12,len(a)))
    if sim>=0.5 or han>60:
        stemlike.append(r); continue
    if RESID.search(b) or GARB.search(b):
        badbody.append((r,"残文/乱码")); continue
    # 悬空：前导悬空标点起头，剥净后 ≤2 字符且无数字无汉字
    head_open=bool(re.match(u"^[．。，,；;：:、（）()【】\s]",b))
    core=re.sub(u"[。．，,；;：:、（）()【】\s°π∥≠＝=+\-−×÷/]","",a)
    if head_open and len(core)<=2 and not re.search(u"[0-9一-龥]",core):
        badbody.append((r,"悬空残片")); continue
    clean.append(r)

print("干净可清标",len(clean)," 串题错位",len(stemlike)," 悬空/残文",len(badbody)," 空壳",len(shell))
print("\n--- 干净 ---")
for r in clean: print("  #%d %s"%(r["id"],repr((r["answer"] or "")[:50])))
print("\n--- 串题 ---")
for r in stemlike: print("  #%d han=%d %s"%(r["id"],len(re.findall(u'[一-龥]',r['answer'] or '')),repr((r['answer'] or '')[:40])))
print("\n--- 悬空/残文 ---")
for r,tag in badbody: print("  #%d [%s] %s"%(r["id"],tag,repr((r["answer"] or "")[:40])))
print("\n--- 空壳 ---")
for r in shell: print("  #%d"%r["id"])
con.close()
