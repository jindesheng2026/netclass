import io
p=r'E:\jin\netclass\tools\fix_meta_book.py'
t=io.open(p,encoding='utf-8-sig').read()
old="""        if not old_term:
            t = ''
            for v, pat in TERM_RE:"""
new="""        if not old_term:
            t = ''
            # “全册/上下册/两册”这类跨册卷不能定册
            if re.search(r'全册|上下册|两册|全一册', text):
                pass
            else:
              for v, pat in TERM_RE:"""
assert old in t
t=t.replace(old,new)
# 缩进修正：把 for 块内的两行提升为 14 空格
t=t.replace("""              for v, pat in TERM_RE:
                if re.search(pat, nm) or re.search(pat, pt):
                    t = v
                    break""","""              for v, pat in TERM_RE:
                if re.search(pat, nm) or re.search(pat, pt):
                    t = v
                    break""")
io.open(p,'w',encoding='utf-8',newline='').write(t)
print('ok')
