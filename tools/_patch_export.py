import io, re, os
root = r"E:\jin\netclass\templates"
def patch(fn, pairs):
    p = os.path.join(root, fn)
    s = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        if a not in s:
            print("MISS", fn, a[:50]); continue
        s = s.replace(a, b)
    io.open(p, "w", encoding="utf-8").write(s)
    print("ok", fn)

dis = ' {% if not (u.role==\'teacher\' or u.approved) %}disabled title="导出 Word 需要老师在「账号审核」里开通"{% endif %}'
patch("drill.html", [
 ('<button class="btn" type="submit" formaction="{{ url_for(\'export_drill\') }}?answers=0">导出 Word · 学生版</button>',
  '<button class="btn" type="submit" formaction="{{ url_for(\'export_drill\') }}?answers=0"' + dis + '>导出 Word · 学生版</button>'),
])
patch("challenge.html", [
 ('<button class="btn" type="submit" formaction="{{ url_for(\'export_challenge\') }}?answers=0">导出 Word · 学生版</button>',
  '<button class="btn" type="submit" formaction="{{ url_for(\'export_challenge\') }}?answers=0"' + dis + '>导出 Word · 学生版</button>'),
])
patch("calc.html", [
 ('<button class="btn sm" type="submit">导出Word</button>',
  '<button class="btn sm" type="submit"' + dis + '>导出Word</button>'),
])
