# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
p = r"E:\jin\netclass\题库检测规则.MD"
add = """

## D187 原卷下载纳入账号审核（2026-12-06）

**问题**：导出 Word 早就要求老师开通（`approved=1`），但 `/download/<rid>`（下载/打印原卷）只要求登录——待审核学员能把 docx/pdf 原卷直接拖走，审核形同虚设。

**口径（与导出 Word 统一）**：老师不受限；学员（含卡密用户）必须 `approved=1`。在线做题、看题、题目预览、图片全部不受这条限制——审核只管「把源文件拿走」。

**改动**：
1. `download()` 加判断，被挡时 `flash` + `redirect(request.referrer or url_for('index'))`，不再返回文件。
2. `paper.html`：下载 + 导出学生版 + 导出答案版收进同一个 `{% if u.role=='teacher' or u.approved %}`，未开通只显示一条虚线提示「下载原卷和导出 Word 要老师在「账号审核」里开通这个账号…在线做题现在就能用」。
3. `library.html`：下载列未开通显示「下载需老师开通」。
4. `calc.html`：两处下载链接（卡片版、表格版）同样处理；表格版的缩进与卡片版不同，`replace_all` 只替换到一处，第二处要单独改。
5. 注册成功提示同步成「导出试卷和下载原卷需要老师确认账号」。

**顺带修的漏洞**：`/paper/<rid>/parse`（重新解析）原先是 `@login_required`，任何学员都能点「重新解析」，带 `force=1` 会强制重建这份卷子的题目——改卷成绩会跟着错位。已改 `@teacher_required`，模板里「重新解析」按钮也只给老师。

**实测**（探针账号现建现删，`users` 保持 11）：
- 待审核学员：`/paper/738828` 200 但三个按钮全不显示、只有提示；`/download/738828` 302 且提示「账号审核」；`/calc` 显示「下载需老师开通」。
- 开通后（`approved=1`）：三个按钮全出、`/download` 200。
- 老师：`/download/738828` 200（460 KB）；按钮齐全。
- 学员 POST `/paper/738828/parse` → 403（改前 200 会真解析）。
- 全站冒烟 0 异常。

**已知未处理**：`/aids`（答案索引，老师页）里的「下载」链接没加前端判断，但那个页面本身 `teacher_required`，不受影响。
"""
s = io.open(p, encoding="utf-8").read()
io.open(p, "w", encoding="utf-8").write(s.rstrip() + add)
print("规则行数", len(io.open(p, encoding="utf-8").read().splitlines()))
