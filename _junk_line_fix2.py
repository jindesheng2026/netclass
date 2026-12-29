# -*- coding: utf-8 -*-
import sys, re, csv, time, collections, random
sys.path.insert(0, r'E:\jin\netclass')
import db
HAN=re.compile(r'[\u4e00-\u9fff]')
R_PAGE=re.compile(r'^(页|共\s*\d+\s*页|第\s*\d+\s*页|\s*/\s*\d+\s*/?\s*)$')
R_SECT=re.compile(r'^(专题|第)\s*\d+\s*(讲|课时|单元)?|^(题型|考点)\s*[一二三四五六七八九十\d]+')
R_BOOK=re.compile(r'(分层练习|预习讲义|专项练习|课后练习|课时练习|同步练习|提高训练|基础过关)')
R_VER=re.compile(r'[（(]\s*(学生版|解析版|教师版|教师用书|含答案|无答案)\s*[）)]')
R_TAG=re.compile(r'^【[^】]{1,10}】')
R_WM=re.compile(r'(公众号|微信号|QQ\s*群|扫码|关注我们|资料库)')
def junk(ln):
    s=ln.strip()
    if not s or len(s)>60: return False
    if not HAN.search(s): return False
    if '【来源】' in s or '【IMG:' in s: return False
    if re.search(r'例题|点评|解答|考查知识点|解：|答：|证明：|题图', s): return False
    if re.match(r'[（(]', s) and '·' in s: return False
    if R_PAGE.match(s): return '页'
    if R_BOOK.search(s): return '练习册'
    if R_VER.search(s): return '版本'
    if R_SECT.match(s) and len(s)<=40: return '章节题组'
    if R_WM.search(s): return '水印'
    return False
def clean(s): return ''.join(ch for ch in (s or '') if not (0xD800<=ord(ch)<=0xDFFF))
t0=time.time(); tot=0; rows=[]; rids=set(); kind=collections.Counter(); res=0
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
                if k: dels.append(k)
                else: keep.append(ln)
            if not dels: continue
            nk=re.sub(r'\n{3,}','\n\n','\n'.join(keep).strip())
            if len(nk)<12: continue
            if len(dels)>max(3,len(lines)*0.4): continue
            for k in set(dels): kind[k]+=1
            if any(junk(x) for x in nk.split('\n')): res+=1
            rids.add(q[1])
            dl='\n'.join(x.strip() for x in lines if junk(x))
            rows.append((q[1],q[0],q[2],q[3],len(dels),'/'.join(sorted(set(dels))),clean(s),clean(nk),clean(dl)))
print('总',tot,'目标',len(rows),'约%.2f%%'%(len(rows)*100.0/tot),'涉卷',len(rids),'残留再命中',res,'%.0fs'%(time.time()-t0))
print('判据',kind.most_common())
p=r'E:\jin\netclass\data\export\题干页脚行清理_dry_20261213.csv'
with open(p,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['rid','qid','seq','pickable','删行数','判据','旧题干','新题干','被删行'])
    w.writerows(rows)
print('->',p)
random.seed(3)
for r in random.sample(rows,min(16,len(rows))):
    print('\nrid=%s seq=%s %s' % (r[0],r[2],r[5]))
    print('  DEL:',' || '.join(r[8].split('\n')[:2])[:110])
    print('  新:', r[7].replace('\n',' / ')[:120])
