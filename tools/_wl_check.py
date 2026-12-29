import sys, time
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
import app
t0=time.time()
with app.app.app_context():
    wl = app.warm_left(force=True)
print("各模式剩余（%.1fs）：" % (time.time()-t0))
for k,v in wl.items(): print("   %-16s %6d" % (k, v))
