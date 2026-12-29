import requests, re
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for url in ("/paper/735459","/teacher"):
    h=s.get("http://127.0.0.1:8000"+url, timeout=40).text
    print("=== ", url, len(h), "mfrac:", h.count("mfrac"), "sup:", h.count("<sup"))
    i=h.find("1740362")
    j=h.find("26x", i) if i>0 else -1
    if j>0: print(h[j-420:j+80].replace("\n"," "))
