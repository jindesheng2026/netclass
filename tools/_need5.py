import sys, re, csv, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext,size from resources where parse_status='pending' and coalesce(subject,'')='' and lower(ext) in ('.doc','.docx','.pdf')")
JUNK = re.compile(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解')
cand=[r for r in rows if ('初中' in (r['path'] or '') or '中考' in (r['path'] or '')) and not JUNK.search(r['name'] or '')]
def norm(n):
    n=re.sub(r'\.(docx?|pdf)$','',n,flags=re.I); n=re.sub(r'[（(]\d+[）)]$','',n); return re.sub(r'\s+','',n)
seen={}
for r in cand: seen.setdefault(norm(r['name'] or ''),[]).append(r)
need=[]
for k,v in seen.items():
    r0=sorted(v, key=lambda x: 0 if not re.search(r'[（(]\d+[）)]$', x['name'] or '') else 1)[0]
    key = k.replace('解析版','').replace('word','').replace('（','').replace('）','')
    hit=db.q1("select id from resources where id<>? and name like ? and parse_status='parsed' and answer_count>=3 limit 1",(r0['id'],'%'+key[:10]+'%'))
    if not hit: need.append(r0)
print('仍需解析', len(need))
with open('data/待解析_空科目_初中卷.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['id','name','path','ext','size'])
    for r in need: w.writerow([r['id'],r['name'],r['path'],r['ext'],r['size']])
for r in need: print('   ', (r['name'] or '')[:60])
