# -*- coding: utf-8 -*-
import sys, re, csv, time, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db
R_PAGE=re.compile(r'^(页|共\s*\d+\s*页|第\s*\d+\s*页)$')
R_SECT=re.compile(r'^(专题\s*\d+|第\s*\d+\s*讲|题型\s*[一二三四五六七八九十\d]+|考点\s*\d+)\s*')
R_BOOK=re.compile(r'(分层练习|预习讲义|专项练习|课后练习|课时练习)')
R_VER=re.compile(r'[（(]\s*(学生版|解析版|教师版|教师用书)\s*[）)]')
R_WM=re.compile(r'(公众号|微信号|QQ\s*群|扫码|关注我们|瑾言教育|资料库)')
def junk(ln):
    s=ln.strip()
    if len(s)<1 or len(s)>45: return False
    if '【来源】' in s or '【IMG:' in s: return False
    if re.search(r'例题|分析|点评|解答|考查知识点|解：|答：|证明：', s): return False
    if R_PAGE.match(s): return '页'
    if R_BOOK.search(s): return '书名/练习册'
    if R_VER.search(s) and len(s)<=45: return '版本'
    if R_SECT.match(s) and len(s)<=32: return '章节/题型'
    if R_WM.search(s): return '水印'
    return False
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time(); tot=0; rows=[]; rids=set(); pk=collections.Counter(); kind=collections.Counter()
with db.db() as c:
    c.execute('PRAGMA busy_timeout=300000')
    cur=c.execute('select id,resource_id,seq,pickable,stem from questions')
    while True:
        b=cur.fetchmany(2000)
        if not b: break
        for q in b:
            tot+=1
            s=q[4] or ''
            lines=s.split('\n')
            keep=[]; dels=[]
            for ln in lines:
                k=junk(ln)
                if k: dels.append((k,ln.strip()))
                else: keep.append(ln)
            if not dels: continue
            nk='\n'.join(keep).strip()
            nk=re.sub(r'\n{3,}','\n\n',nk)
            if len(nk)<12: continue
            if len(dels)>max(3,len(lines)*0.4): continue
            hit=collections.Counter(k for k,_ in dels)
            for k in hit: kind[k]+=1
            rids.add(q[1]); pk[q[3]]+=1
            rows.append((q[1],q[0],q[2],q[3],len(dels),'/'.join('%s×%d'%(k,v) for k,v in hit.items()),clean(s),clean(nk)))
print('总',tot,'目标',len(rows),'约%.2f%%'%(len(rows)*100.0/tot),'涉卷',len(rids),'%.0fs'%(time.time()-t0))
print('判据',kind.most_common())
print('pickable',pk.most_common())
p=r'E:\jin\netclass\data\export\题干页脚行清理_dry_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','seq','pickable','删行数','判据','旧题干','新题干'])
    w.writerows(rows)
print('->',p)
random.seed(11)
for r in random.sample(rows,min(14,len(rows))):
    print('\nrid=%s seq=%s %s' % (r[0],r[2],r[5]))
    print('  DEL:',' || '.join([x.strip() for x in r[7].split('\n') if junk(x)][:2])[:100])
    print('  新全文:', r[7].replace('\n',' / ')[:110])
