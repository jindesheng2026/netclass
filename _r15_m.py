import os
print("stemjunk.py", os.path.exists("stemjunk.py"))
src=open("stemjunk.py",encoding="utf-8").read()
print(src[:5000])
