import urllib.request, http.cookiejar, re
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.open("http://127.0.0.1:8000/login", data=b"username=teacher&password=zhycsz59").read()
for u in ("/q/1925572", "/paper/736727"):
    r = op.open("http://127.0.0.1:8000" + u)
    b = r.read().decode("utf-8", "ignore")
    print(u, r.status, "len", len(b), "| ¹", b.count("¹"), "£", b.count("£"), "≠", b.count("≠"), "≤", b.count("≤"))
    if u == "/q/1925572":
        i = b.find("二次函数")
        print(re.sub(r"<[^>]+>", "", b[i:i+260]).replace("\n"," "))
