import sqlite3,re,collections,time
t0=time.time()
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=180); c.text_factory=str; cur=c.cursor()
rows=cur.execute("select id,resource_id,stem,options,answer,analysis from questions").fetchall()
print('总题',len(rows))
cnt=collections.Counter(); res=collections.Counter(); qhit=collections.Counter()
byres=collections.defaultdict(lambda: [0,0])   # 卷 -> [Symbol字数, 其他PUA字数]
for qid,rid,s,o,a,an in rows:
    txt=(s or '')+(o or '')+(a or '')+(an or '')
    if not txt: continue
    for ch in txt:
        cp=ord(ch)
        if 0xE000<=cp<=0xF8FF:
            cnt[cp]+=1; res[rid]+=1
            if cp<=0xF0FF: byres[rid][0]+=1
            else: byres[rid][1]+=1
    for ch in txt:
        cp=ord(ch)
        if 0xE000<=cp<=0xF8FF: qhit[qid]+=1; break
print('PUA 字符总数',sum(cnt.values()),'涉及卷',len(res),'涉及题',len(qhit),'耗时 %.1fs'%(time.time()-t0))
sym=[(cp,n) for cp,n in cnt.items() if cp<=0xF0FF]
oth=[(cp,n) for cp,n in cnt.items() if cp>0xF0FF]
print('Symbol区(<=F0FF) 字符',sum(n for _,n in sym),'码位数',len(sym))
print('其他PUA(>F0FF) 字符',sum(n for _,n in oth),'码位数',len(oth))
print('--- Symbol 区 top25')
for cp,n in sorted(sym,key=lambda x:-x[1])[:25]: print('  U+%04X %d' % (cp,n))
print('--- 其他区 top15')
for cp,n in sorted(oth,key=lambda x:-x[1])[:15]: print('  U+%04X %d' % (cp,n))
pure=[r for r,(a,b) in byres.items() if a>0 and b==0]
print('纯Symbol卷',len(pure),'| 混合卷',len([r for r,(a,b) in byres.items() if a>0 and b>0]),'| 纯其他卷',len([r for r,(a,b) in byres.items() if a==0 and b>0]))
import json
json.dump({'cnt':{str(k):v for k,v in cnt.items()},'res':{str(k):v for k,v in res.items()}},open(r'E:\jin\netclass\data\export\_pua_stat.json','w'))
print('落盘 _pua_stat.json')
