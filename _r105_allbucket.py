# -*- coding: utf-8 -*-
"""全库在池分桶统计（16 进程），复用 gx_scan.inspect，输出各桶在池题量。dry-run。"""
import sqlite3, os, multiprocessing as mp, collections, importlib.util
ROOT=r'E:\jin\netclass'; DB=os.path.join(ROOT,'data','app.db')
spec=importlib.util.spec_from_file_location('gx',os.path.join(ROOT,'tools','gx_scan.py'))
gx=importlib.util.module_from_spec(spec); spec.loader.exec_module(gx)

def load():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    rows=c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
        q.has_answer,q.pickable,q.is_final,COALESCE(q.opts_bad,0) ob,COALESCE(q.cond_bad,0) cb,
        q.txt_reason,q.cond_reason,rr.dup_of,rr.stage,rr.subject,rr.grade
        FROM questions q JOIN resources rr ON q.resource_id=rr.id""").fetchall()
    data=[]
    for r in rows:
        inpool=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['ob']==0 and r['dup_of'] is None)
        data.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['stem'],r['options'],r['answer'],
            r['analysis'],r['images'],r['has_answer'],r['pickable'],r['is_final'],r['ob'],r['cb'],
            r['txt_reason'],r['cond_reason'],r['dup_of'],inpool,r['grade'],r['subject']))
    c.close(); return data

def _w(ch): return [gx.inspect(x[:17]) for x in ch]

def main():
    data=load(); print('全库',len(data),' 在池',sum(1 for x in data if x[16]))
    nproc=min(16,mp.cpu_count()); chunks=[data[i::nproc] for i in range(nproc)]
    with mp.Pool(nproc) as p:
        res=[x for pp in p.map(_w,chunks) for x in pp]
    pool={x[0]:x[17] for x in data}
    by=collections.defaultdict(lambda:[0,0])
    for qid,rid,seq,qt,stem,hits in res:
        for b in hits:
            by[b][0]+=1
            if pool.get(qid): by[b][1]+=1
    print(f"{'桶码':24s} {'命中':6s} {'在池':6s}")
    for b in sorted(by): print(f"{b:24s} {by[b][0]:6d} {by[b][1]:6d}")

if __name__=='__main__': main()
