import os, json, shutil, sys, time
sys.stdout.reconfigure(encoding="utf-8")
safe=json.load(open(r"E:\jin\netclass\data\backup\_orphan_media_20261206.json"))
root=r"E:\jin\netclass\data\media"
t0=time.time(); freed=0; nf=0; ok=0; fail=0
for nm in safe:
    p=os.path.join(root,nm)
    if not os.path.isdir(p): continue
    for r_,_,fs in os.walk(p):
        for f in fs:
            try: freed+=os.path.getsize(os.path.join(r_,f)); nf+=1
            except OSError: pass
    try:
        shutil.rmtree(p); ok+=1
    except Exception as e:
        fail+=1; print("失败", nm, e)
print("删目录 %d/%d，失败 %d，文件 %d，释放 %.2f GB，%.0fs" % (ok, len(safe), fail, nf, freed/1073741824, time.time()-t0))
left=[e.name for e in os.scandir(root) if e.is_dir()]
print("剩余媒体目录:", len(left))
