# -*- coding: utf-8 -*-
import json, re, sys, os
traj=r"C:\Users\Lenovo\AppData\Local\Doubao\User Data\Default\.doubao\agent_mode\workspace\.sessions\38456577886446850\agents\m_0cwGrSZG6lW\system\trajectory.jsonl"
ids=[]; seen=set(); msgs=[]
if os.path.exists(traj):
    for line in open(traj,encoding="utf-8",errors="ignore"):
        try: o=json.loads(line)
        except: continue
        if o.get("role")!="user": continue
        c=o.get("content")
        if isinstance(c,list):
            c=" ".join(x.get("text","") for x in c if isinstance(x,dict))
        if not isinstance(c,str): continue
        for m in re.findall(r"#(\d{6,7})",c):
            if m not in seen:
                seen.add(m); ids.append(m)
        if c.strip(): msgs.append(c.strip().replace("\n"," ")[:120])
print("用户报过题号(按序):",len(ids))
print(ids)
print("\n--- 用户消息摘录 ---")
for m in msgs: print("•",m)
