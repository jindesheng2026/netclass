# -*- coding: utf-8 -*-
"""从同目录配对的「教师版/解析版/答案版」给 noanswer 卷补答案。
只 UPDATE answer/analysis/has_answer，绝不动 stem/options/images。

用法：
  python tools/fill_answers_pc.py dry 20
  python tools/fill_answers_pc.py run
"""
import csv, json, os, re, sys, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT); os.chdir(ROOT)
import db, parser, textkit

TMP=os.path.join(ROOT,'data','_ans_tmp')
def norm(s): return re.sub(r'\s+','',s or '')
def key_of(stem):
    s=re.sub(r'【IMG[^】]*】','',stem or ''); s=norm(s)
    return s[:16] if len(s)>=16 else s
def read_qs(path, rid, subj):
    media=os.path.join(TMP,str(rid)); os.makedirs(media,exist_ok=True)
    try:
        lines,_=textkit.extract_text_lines(path, media, 'a%d'%rid)
    except Exception as e:
        return [], '抽取失败:%s'%e
    if not lines: return [], '无文字层'
    qs=parser.parse_lines(lines, '', subj) or []
    return qs, ''

def main(mode='dry', limit=0):
    spec=json.load(open('data/_ans_class.json',encoding='utf-8'))
    B=spec['B']
    if limit: B=B[:limit]
    out=[]; tot_got=0; tot_q=0; bad=[]
    t0=time.time()
    for k,(rid,fn) in enumerate(B,1):
        r=db.q1("SELECT id,name,path,subject,question_count FROM resources WHERE id=?",(rid,))
        if not r: continue
        src=os.path.join(os.path.dirname(r['path'] or ''), fn)
        if not os.path.exists(src):
            bad.append((rid,r['name'][:40],'源文件不存在')); continue
        tqs,err=read_qs(src, rid, r['subject'])
        if not tqs:
            bad.append((rid,r['name'][:40],err or '切不出题')); continue
        mine=db.qall("SELECT id,seq,stem,answer FROM questions WHERE resource_id=? ORDER BY seq",(rid,))
        used=set(); got=0; pairs=[]
        for q in mine:
            k2=key_of(q['stem'])
            if len(k2)<8: continue
            for i,t in enumerate(tqs):
                if i in used: continue
                if key_of(t.get('stem',''))[:len(k2)]==k2:
                    used.add(i)
                    ans=(t.get('answer') or '').strip(); ana=(t.get('analysis') or '').strip()
                    if ans or ana:
                        got+=1; pairs.append((q['id'],ans,ana))
                    break
        tot_got+=got; tot_q+=len(mine)
        out.append({'rid':rid,'name':r['name'][:56],'库内':len(mine),'配上':got,
                    '教师版题数':len(tqs),'可用':len(pairs)})
        if k%20==0: print('  ...%d/%d 卷，累计配上 %d 题，%.0fs'%(k,len(B),tot_got,time.time()-t0),flush=True)
    with open('data/答案外补_清单.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=['rid','name','库内','配上','教师版题数','可用']); w.writeheader(); w.writerows(out)
    print('\n处理 %d 卷，库内共 %d 题，配上答案 %d 题（%.1f%%），配不上 %d 卷' %
          (len(out),tot_q,tot_got,tot_got*100.0/max(tot_q,1),len(bad)))
    print('\n命中率最低的 10 卷（反映配对是否可信）：')
    for x in sorted(out,key=lambda y:y['配上']/max(y['库内'],1))[:10]:
        print('  %-56s 库内%3d 配上%3d' % (x['name'],x['库内'],x['配上']))
    if bad:
        print('\n失败 %d 卷：'%len(bad))
        for b in bad[:8]: print('   #%-6d %-40s %s'%b)
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'dry'
    lim=int(sys.argv[2]) if len(sys.argv)>2 else 0
    try: main(mode,lim)
    finally:
        import shutil; shutil.rmtree(TMP,ignore_errors=True)
