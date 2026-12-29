p=r'E:\jin\netclass\_qedge_scan.py'
s=open(p,encoding='utf-8').read()
s=s.replace("for qid, rid, seq, stem, pick, sub in cur:", "for qid, rid, seq, stem, pick in cur:")
open(p,'w',encoding='utf-8').write(s); print('ok')
