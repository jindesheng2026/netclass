# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro", uri=True)
con.row_factory = sqlite3.Row

# 网址：明确 http/https/www 前缀；裸域名后不跟字母（排除 computer/cook/come/comes）
URL = re.compile(r"https?://[^\s，。、）)【】\]\"']+|www\.[^\s，。、）)【】\]\"']+|[a-z0-9][a-z0-9-]{1,20}\.(?:cn|com|net|org|cc|xyz)(?![a-z])")
# 推广词：需与引流动作共现
ADW = re.compile(r"加微信\s*[:：]?\s*[\dA-Za-z]{5,}|微信号|微信公众号|扫码(关注|加群|领取|下载)|关注晓慧老师|更多资料(扫码|关注|领取)|专业学习资料平台|网资源|绿色圃中小学|淘宝店|微店|复习资料(：|访问|加)|复习资料请访问|学习资料平台")
def ad_hits(text):
    out=[]
    for m in URL.finditer(text or ""): out.append(m.group(0))
    for m in ADW.finditer(text or ""): out.append(m.group(0))
    return out

rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
stem_ad, ans_ad, both = [], [], []
for r in rows:
    sh = ad_hits(r["stem"] or "")
    ah = ad_hits(r["answer"] or "")
    if sh:
        (stem_ad if not ah else both).append((r["id"],r["resource_id"],r["qtype"],"|".join(dict.fromkeys(sh)),(r["stem"] or "")[:55].replace("\n"," ")))
    elif ah:
        ans_ad.append((r["id"],r["resource_id"],r["qtype"],"|".join(dict.fromkeys(ah)),(r["answer"] or "")[:55].replace("\n"," ")))

print("题干广告:", len(stem_ad), " 答案广告:", len(ans_ad), " 双字段:", len(both))
out=os.path.join(ROOT,"data","export","d518_ad_clean.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(fh); w.writerow([u"档",u"题ID",u"卷ID",u"题型",u"广告标记",u"片段"])
    for tag,arr in [("题干",stem_ad),("答案",ans_ad),("双字段",both)]:
        for x in arr: w.writerow([tag,x[0],x[1],x[2],x[3],x[4]])
for tag,arr in [("题干",stem_ad),("答案",ans_ad),("双字段",both)]:
    print("\n== %s ==" % tag)
    for x in arr[:20]:
        print("  #%d rid=%s [%s] %s | %s" % x)
con.close()
