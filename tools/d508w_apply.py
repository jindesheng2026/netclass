# -*- coding: utf-8 -*-
"""D508W 存量摘除：从 images 清单 + stem/options/answer/analysis 闭合 IMG 标记移除跃哥水印。
媒体实体不物理删除。--dry 出 diff 台账；--apply 备份后写库 + q_review_log 留痕。"""
import os, io, sys, csv, json, re, sqlite3, time, collections
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
MEDIA=r'E:\jin\netclass\data\media'
DB=r'E:\jin\netclass\data\app.db'
WMCSV=r'E:\jin\netclass\data\export\_d508w_水印总集_20261218.csv'
IMG=re.compile(r'【IMG:([^】]+)】')
wm={}
for r in list(csv.reader(open(WMCSV,encoding='utf-8-sig')))[1:]:
    wm[(r[0],r[1])]=r[2]
APPLY='--apply' in sys.argv
c=sqlite3.connect(r'file:%s?mode=ro'%DB,uri=True); c.row_factory=sqlite3.Row
EXEMPT={1203066,1202862,1048129,143400,807060}
golden={x['qid'] for x in c.execute("SELECT qid FROM golden_truth")}
ans={x['question_id'] for x in c.execute("SELECT question_id FROM answers")}

def strip_text(v, wm_fns):
    """整串摘除闭合 IMG 段；返回新文本。"""
    def repl(m):
        return '' if m.group(1) in wm_fns else m.group(0)
    nv=IMG.sub(repl, v or '')
    return re.sub(r'[ \t\u3000]{2,}',' ',nv).strip()

def strip_options(v, wm_fns):
    """options 为 JSON 数组：逐元素摘除；解析失败退回整串摘除。返回 (新值, 是否数组)。"""
    try:
        j=json.loads(v)
        if isinstance(j,list):
            nj=[strip_text(o, wm_fns) for o in j]
            return json.dumps(nj, ensure_ascii=False), True
    except Exception:
        pass
    return strip_text(v, wm_fns), False

plan=[]; broken=[]; safety=collections.Counter()
for q in c.execute("SELECT id,resource_id,stem,options,answer,analysis,images,pickable FROM questions"):
    rid=str(q['resource_id'])
    try: imgs=[str(x) for x in (json.loads(q['images'] or '[]') or [])]
    except Exception: imgs=[]
    fields={'stem':q['stem'] or '','options':q['options'] or '','answer':q['answer'] or '','analysis':q['analysis'] or ''}
    fld_imgs={k:IMG.findall(v) for k,v in fields.items()}
    wm_fns={fn for fn in imgs+fld_imgs['stem']+fld_imgs['options']+fld_imgs['answer']+fld_imgs['analysis'] if (rid,fn) in wm}
    if not wm_fns: continue
    if q['id'] in golden: safety['golden']+=1; continue
    if q['id'] in ans: safety['answers']+=1; continue
    if q['id'] in EXEMPT: safety['exempt']+=1; continue
    miss=[fn for fn in wm_fns if not os.path.exists(os.path.join(MEDIA,rid,fn))]
    if miss: safety['file_missing']+=1; continue
    # 断头标记：水印 fn 出现在文本但不在闭合 IMG 段（不自动摘）
    for k,v in fields.items():
        for fn in wm_fns:
            if fn in v and f'【IMG:{fn}】' not in v:
                broken.append((q['id'],rid,k,fn))
    new_fields={}; new_imgs=[x for x in imgs if x not in wm_fns]
    for k,v in fields.items():
        if k=='options':
            new_fields[k],_=strip_options(v, wm_fns)
        else:
            new_fields[k]=strip_text(v, wm_fns)
    changed = (new_imgs!=imgs) or any(new_fields[k]!=fields[k] for k in fields)
    if changed:
        plan.append(dict(qid=q['id'],rid=rid,pick=q['pickable'],wm=sorted(wm_fns),
            old_imgs=imgs,new_imgs=new_imgs,old=fields,new=new_fields))

print('计划摘除题',len(plan),'在池',sum(1 for p in plan if p['pick']==1),'池外',sum(1 for p in plan if p['pick']!=1))
print('安全拦截',dict(safety),'断头标记(不自动摘)',len(broken))
for b in broken: print('  断头',b)
OUT=r'E:\jin\netclass\data\export\_d508w_摘除_diff_20261218.csv'
with open(OUT,'w',newline='',encoding='utf-8-sig') as fp:
    w=csv.writer(fp); w.writerow(['qid','rid','pickable','wm_files','old_images','new_images'])
    for p in plan:
        w.writerow([p['qid'],p['rid'],p['pick'],';'.join(p['wm']),json.dumps(p['old_imgs'],ensure_ascii=False),json.dumps(p['new_imgs'],ensure_ascii=False)])
print('diff台账',OUT)
if not APPLY:
    print('（dry-run，未写库）。示例 diff：')
    for p in plan[:3]:
        print(f"#{p['qid']} rid{p['rid']} pick{p['pick']} wm={p['wm']}")
        for k in ('stem','options','answer','analysis'):
            if p['old'][k]!=p['new'][k]:
                print(f"  {k} OLD: {p['old'][k][:90]}")
                print(f"  {k} NEW: {p['new'][k][:90]}")
    c.close(); sys.exit(0)

# ---- apply ----
ts=time.strftime('%Y-%m-%d %H:%M:%S')
ts_file=time.strftime('%Y%m%d_%H%M%S')
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute('PRAGMA busy_timeout=180000')
bak=[]
for p in plan:
    con.execute("UPDATE questions SET stem=?,options=?,answer=?,analysis=?,images=? WHERE id=?",
        (p['new']['stem'],p['new']['options'],p['new']['answer'],p['new']['analysis'],json.dumps(p['new_imgs'],ensure_ascii=False),p['qid']))
    bak.append(dict(qid=p['qid'],rid=p['rid'],old=p['old'],old_images=p['old_imgs'],new_imgs=p['new_imgs']))
    con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
        (p['qid'],int(p['rid']),'D508W','manual_edit',json.dumps({'strip_wm':p['wm']},ensure_ascii=False),2,ts))
con.commit()
os.makedirs(r'E:\jin\netclass\data\backup',exist_ok=True)
json.dump(bak,open(r'E:\jin\netclass\data\backup\D508W_水印摘除_%s.json'%ts_file,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('写库完成，摘除题',len(plan),'备份 data\\backup\\D508W_水印摘除_%s.json'%ts_file)
