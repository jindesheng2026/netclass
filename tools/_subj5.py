import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path,ext from resources where parse_status='pending' and coalesce(subject,'')=''")
DOC = {'.doc','.docx','.pdf'}
cand=[]
for r in rows:
    p=r['path'] or ''; nm=r['name'] or ''
    if not ('初中' in p or '中考' in p): continue
    if (r['ext'] or '').lower() not in DOC: continue
    if re.search(r'讲义|学案|教案|知识|考点|总结|归纳|背诵|提纲|专题|专项|培优|压轴|举一反三|全解|答案册|参考答案|每日一练|天天练|课时|作业|同步|答题卡|听力|词汇|作文|教材|计划|课件|导学|复习|汇编|目录|说明|分析|讲解', nm): continue
    cand.append(r)
print('可解析候选', len(cand))
def norm(n):
    n = re.sub(r'\.(docx?|pdf)$','',n, flags=re.I)
    n = re.sub(r'[（(]\d+[）)]$','',n)
    return re.sub(r'\s+','',n)
seen={}
for r in cand:
    k=norm(r['name'] or ''); seen.setdefault(k,[]).append(r)
dup=[r for k,v in seen.items() if len(v)>1 for r in v[1:]]
print('同名重复（同批内）', len(dup))
# 全库是否已有解析好的同名校
exist=0; missing=[]
for k,v in seen.items():
    r0=v[0]
    hit=db.q1("select id,parse_status,subject,question_count qn,answer_count an from resources where id<>? and name like ? and parse_status='parsed' order by answer_count desc limit 1",(r0['id'], '%'+k.replace('解析版','').replace('word','')[:12]+'%'))
    if hit and (hit['an'] or 0)>=3: exist+=1
    else: missing.append(r0)
print('库内已有同名解析好的', exist, '；仍缺', len(missing))
for r in missing[:15]: print('   缺:', (r['name'] or '')[:50], '|', (r['path'] or '')[-40:])
