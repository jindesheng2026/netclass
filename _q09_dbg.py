import sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
rid, fn = 734535, "p734535_p46_3.png"
print("px:", app._img_px(rid, fn))
print("size(外框):", app._img_size(rid, fn))
print("kind:", app._img_kind(rid, fn))
print("ink:", app._img_ink(rid, fn))
print("color:", app._img_color(rid, fn))
import inspect
