import re
p=open(r"E:\jin\netclass\tools\fix_sup.py",encoding="utf-8").read()
p=p.replace('''print('\\n--- 抽样 12 ---')
for r, s2, a2, w2 in plan[:12]:''','''print('\\n--- 抽样 12（仅题干有变化）---')
shown=0
for r, s2, a2, w2 in plan:
    if s2 == (r['stem'] or ''): continue''')
p=p.replace('''    print('    后:', repr(s2[:120]))''','''    print('    后:', repr(s2[:120]))
    shown+=1
    if shown>=12: break''')
open(r"E:\jin\netclass\tools\fix_sup.py","w",encoding="utf-8").write(p)
print("ok")
