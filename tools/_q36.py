import sys, os, re, json, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass'); sys.path.insert(0, r'E:\jin\netclass\tools')
import qc_scan as Q
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
cur.execute("select id,qtype,stem,options,answer from questions where pickable=1")
import collections
seen=collections.Counter()
for qid,qt,st,op,an in cur:
    for code,act in Q.issues(qt,st,op,an):
        key=(code, (st or '')[:26].replace('\n',' '))
        seen[key]+=1
        if seen[key]<=2:
            print('%s | #%s | %s' % (code, qid, (st or '')[:100].replace('\n',' ')))
