import sys, os, json
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
d = json.load(open(r"E:\jin\netclass\data\_q12_fig.json", encoding="utf-8"))
pick = [x for x in d if 700<=x[3]<=2000 and x[4]>=150][:12]
for qid,rid,fn,w,h,ratio,ink in pick:
    col = app._img_color(rid, fn)
    print(qid, fn, f"{w}x{h}", f"ratio={ratio}", f"ink={ink}", f"color={col:.3f}")
