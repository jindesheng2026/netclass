# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 同卷及副本：按题干指纹找副本 rid
rows=c.execute("""SELECT id,resource_id rid,seq,qtype,stem,answer,pickable,has_answer
  FROM questions WHERE resource_id=737818 ORDER BY seq,id""").fetchall()
# 填空体启发：答案单值(短,无分号) 且 题干以 ．/。/ 结尾留空 或 含 ' 个'/' 位'/'为 ' 空格留空
tail=re.compile(r'\s[．。]\s*$|有\s+个|有\s+位|的原数为|写成小数是|还原成')
out=[]
for r in rows:
    if r['qtype']!='solve': continue
    a=(r['answer'] or '').strip(); s=r['stem'] or ''
    if re.search(r'[；;]|见解析|见详解',a): continue
    if len(a)>20: continue
    if tail.search(s) or ('．' in s and len(a)>0 and len(a)<=12):
        out.append(r)
with open(r"data\export\solve混入填空_本卷台账_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","在池","有答案","答案","题干前100"])
    for r in out:
        w.writerow([r['id'],r['rid'],r['seq'],r['pickable'],r['has_answer'],
                    (r['answer'] or '')[:24],(r['stem'] or '').replace('\n',' ')[:100]])
print("本卷 solve 疑似填空:",len(out))
for r in out:
    print(f"#{r['id']} rid{r['rid']} seq{r['seq']} ans={(r['answer'] or '')[:16]!r} | {(r['stem'] or '')[:50].replace(chr(10),' ')}")
c.close()
