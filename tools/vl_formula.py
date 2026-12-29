#!/usr/bin/env python3
"""公式图 → LaTeX / 可渲染文本通道（P2-1）。

现状：本机未装 PaddleOCR / torch，无法离线跑 PaddleOCR-VL-1.8 的 0.9B VLM。
 therefore 本模块提供三层能力：
  1. 可插拔识别后端：HTTP vLLM 服务（VL_OCR_URL / settings.vl_endpoint）→ 本地 paddleocr
     → 无模型时明确返回不可用，不假识别。
  2. MD5 公式词典 data/formula_latex_map.json：同一裁图在库里复用极多，
     人工/模型核验一次，即可按 MD5 批量回填所有题（零模型成本）。
  3. LaTeX → mathfmt 线性式转换：(a)/(b)、√(x)、上标下标，直接可用 app.render_q 渲染。

用法：
  python tools\\vl_formula.py status                     查看后端与词典状态
  python tools\\vl_formula.py recognize <图片路径>        调后端识别单张图
  python tools\\vl_formula.py seed-map                   把已人工核验的样例写入词典
  python tools\\vl_formula.py preview --limit 5000       统计可回填题数（不写库）
  python tools\\vl_formula.py apply --limit 5000         回填已核验映射（备份+日志）
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

DB = os.path.join(ROOT, "data", "app.db")
MEDIA = config.MEDIA_DIR
MAP_PATH = os.path.join(ROOT, "data", "formula_latex_map.json")
INDEX_PATH = os.path.join(ROOT, "data", "formula_md5_index.json")
VENV_PY = os.path.join(ROOT, ".venv_vl", "Scripts", "python.exe")
IMG_RE = re.compile(r"【IMG:([^】]+)】")

# 人工核验过的样例（来自 #1268671 源卷 p22 第 5 图：2/k）
SEED = {
    "1f77df86bc5de8f268692a401e052c4e": {
        "latex": "\\frac{2}{k}", "linear": "(2)/(k)", "source": "D666 #1268671 源卷对照",
        "verified": True,
    },
}


def latex_to_linear(s):
    """把常见 LaTeX 转成 mathfmt 可渲染的线性式（(a)/(b)、√(x)）。"""
    s = s.strip()
    s = re.sub(r"^\\\[|\\\]$|^\$\$|\$\$$|^\\\(|\\\)$", "", s).strip()
    s = s.replace("$", "")
    # \dfrac / \tfrac / \frac 嵌套由内向外展开
    for _ in range(4):
        new = re.sub(r"\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", s)
        if new == s:
            break
        s = new
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
    s = re.sub(r"\\sqrt\[[^\]]*\]\{([^{}]*)\}", r"√(\1)", s)
    for a, b in (("\\times", "×"), ("\\cdot", "•"), ("\\div", "÷"), ("\\pm", "±"),
                 ("\\mp", "∓"), ("\\leq", "≤"), ("\\geq", "≥"), ("\\ne", "≠"),
                 ("\\angle", "∠"), ("\\triangle", "△"), ("\\circ", "°"),
                 ("\\left", ""), ("\\right", ""), ("\\,", ""), ("\\;", ""), ("\\ ", " ")):
        s = s.replace(a, b)
    # ^{...} / ^{-1} → Unicode 上标
    sup = {"0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵",
           "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "-": "⁻", "+": "⁺",
           "n": "ⁿ", "x": "ˣ"}
    s = re.sub(r"\^\{?([0-9\-+nx])\}?", lambda m: "".join(sup.get(c, c) for c in m.group(1)), s)
    sub = {"0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅",
           "6": "₆", "7": "₇", "8": "₈", "9": "₉"}
    s = re.sub(r"_\{?([0-9])\}?", lambda m: sub.get(m.group(1), m.group(1)), s)
    s = re.sub(r"\\(alpha|beta|gamma|theta|pi|mu|lambda|Delta|Omega)",
               lambda m: {"alpha": "α", "beta": "β", "gamma": "γ", "theta": "θ",
                          "pi": "π", "mu": "μ", "lambda": "λ", "Delta": "Δ",
                          "Omega": "Ω"}[m.group(1)], s)
    return re.sub(r"\{([^{}]*)\}", r"\1", s).strip()


def backend_status():
    st = {"http_endpoint": os.environ.get("VL_OCR_URL", ""), "paddleocr": False,
          "paddleocr_vl": False, "rapidocr_geom": os.path.exists(VENV_PY),
          "md5_index": os.path.exists(INDEX_PATH)}
    if st["http_endpoint"]:
        st["http_ok"] = True
    try:
        import paddleocr
        st["paddleocr"] = True
        st["paddleocr_vl"] = hasattr(paddleocr, "PaddleOCRVL")
    except ImportError:
        pass
    try:
        import formula_geom  # noqa: F401
        st["rapidocr_geom"] = True
    except ImportError:
        pass
    return st


def recognize(image_path):
    """调已配置后端识别公式图，返回 {'latex','linear','backend'} 或 {'error':...}。"""
    if not os.path.exists(image_path):
        return {"error": "图片不存在"}
    url = os.environ.get("VL_OCR_URL", "").rstrip("/")
    if url:
        try:
            import base64
            import urllib.request
            b64 = base64.b64encode(open(image_path, "rb").read()).decode()
            body = json.dumps({"image": b64, "task": "formula"}).encode()
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read().decode())
            latex = d.get("latex") or d.get("text") or ""
            if latex:
                return {"latex": latex, "linear": latex_to_linear(latex), "backend": "http"}
            return {"error": "HTTP 后端未返回 latex"}
        except Exception as e:
            return {"error": "HTTP 后端调用失败：%s" % e}
    # 本地确定性后端：几何分数线 + RapidOCR（只认高置信数字/分式/词元）
    try:
        import formula_geom
        res = formula_geom.parse(image_path)
        if res:
            return {"latex": res["latex"], "linear": res["linear"],
                    "backend": "rapidocr-geom", "score": round(res["score"], 4),
                    "auto_verifiable": formula_geom.is_auto_verifiable(res)}
    except ImportError:
        pass
    if os.path.exists(VENV_PY):
        import subprocess
        code = ("import sys,json;sys.path.insert(0,'%s');"
                "import formula_geom as g;"
                "r=g.parse(sys.argv[1]);"
                "print(json.dumps(dict(r,auto_verifiable=g.is_auto_verifiable(r)) if r else {}))"
                % os.path.dirname(os.path.abspath(__file__)))
        try:
            out = subprocess.check_output([VENV_PY, "-c", code, image_path],
                                          stderr=subprocess.DEVNULL, timeout=90)
            d = json.loads(out.decode().strip() or "{}")
            if d.get("linear"):
                d["backend"] = "rapidocr-geom"
                return d
        except Exception:
            pass
    try:
        import paddleocr
        if hasattr(paddleocr, "PaddleOCRVL"):
            eng = paddleocr.PaddleOCRVL()
            res = eng.predict(image_path)
            txt = str(res)
            m = re.search(r"\\\\\[(.*?)\\\\\]", txt, re.S) or re.search(r"\$\$(.*?)\$\$", txt, re.S)
            latex = (m.group(1) if m else txt).strip()
            return {"latex": latex, "linear": latex_to_linear(latex), "backend": "paddleocr-vl"}
    except Exception as e:
        return {"error": "本地 PaddleOCR-VL 不可用：%s" % e}
    return {"error": "未识别到高置信公式（rapidocr-geom 不确定，且未配置 VL_OCR_URL / PaddleOCR-VL）"}


def load_map():
    if os.path.exists(MAP_PATH):
        with open(MAP_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_map(m):
    os.makedirs(os.path.dirname(MAP_PATH), exist_ok=True)
    with open(MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=1)


def md5_of(path):
    try:
        with open(path, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except OSError:
        return ""


def matching_questions(conn, m):
    """返回 [(qid, rid, field, fn, linear)]，只认 verified 映射。"""
    verified = {k: v.get("linear") or latex_to_linear(v.get("latex", ""))
                for k, v in m.items() if v.get("verified") and (v.get("linear") or v.get("latex"))}
    if not verified:
        return []
    idx = {}
    if os.path.exists(INDEX_PATH):
        with open(INDEX_PATH, encoding="utf-8") as f:
            idx = json.load(f).get("files", {})
    cache = {}
    out = []
    for qid, rid, stem, ana in conn.execute(
            "SELECT id,resource_id,stem,analysis FROM questions WHERE pickable=1 "
            "AND (stem LIKE '%【IMG:%' OR analysis LIKE '%【IMG:%')"):
        r = str(rid)
        for field, txt in (("stem", stem or ""), ("analysis", ana or "")):
            for fn in set(IMG_RE.findall(txt)):
                key = (r, fn)
                if key not in cache:
                    h = idx.get(key)
                    if h is None:
                        h = md5_of(os.path.join(MEDIA, r, fn))
                    cache[key] = verified.get(h)
                lin = cache[key]
                if lin:
                    out.append((qid, rid, field, fn, lin))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("status", "recognize", "seed-map", "preview", "apply"))
    ap.add_argument("image", nargs="?")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if a.cmd == "status":
        print(json.dumps(backend_status(), ensure_ascii=False, indent=1))
        m = load_map()
        print("公式词典:", len(m), "条，已核验", sum(1 for v in m.values() if v.get("verified")))
    elif a.cmd == "recognize":
        if not a.image:
            raise SystemExit("请给图片路径")
        print(json.dumps(recognize(a.image), ensure_ascii=False, indent=1))
    elif a.cmd == "seed-map":
        m = load_map()
        m.update(SEED)
        save_map(m)
        print("写入词典", len(SEED), "条，总", len(m))
    elif a.cmd in ("preview", "apply"):
        conn = sqlite3.connect(DB, timeout=180)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=180000")
        hits = matching_questions(conn, load_map())
        print("命中已核验公式映射:", len(hits), "处，涉及题", len({x[0] for x in hits}))
        for h in hits[:8]:
            print(" ", h)
        if a.cmd == "apply" and hits:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bak = os.path.join(ROOT, "data", "backup", "vl_formula_%s.jsonl" % ts)
            byq = {}
            for qid, rid, field, fn, lin in hits:
                byq.setdefault(qid, {"rid": rid, "fields": {}})["fields"].setdefault(field, []).append((fn, lin))
            with open(bak, "w", encoding="utf-8") as f:
                for qid, info in byq.items():
                    row = conn.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
                    f.write(json.dumps(dict(row), ensure_ascii=False) + "\n")
            changed = 0
            for qid, info in byq.items():
                row = conn.execute("SELECT stem,analysis FROM questions WHERE id=?", (qid,)).fetchone()
                new = {}
                for field, pairs in info["fields"].items():
                    s = row[field] or ""
                    for fn, lin in pairs:
                        s = s.replace("【IMG:%s】" % fn, lin, 1)
                    new[field] = s
                sql = ",".join("%s=?" % k for k in new)
                conn.execute("UPDATE questions SET %s WHERE id=?" % sql,
                             list(new.values()) + [qid])
                conn.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) "
                             "VALUES(?,?,?,?,?,?,?)",
                             (qid, info["rid"], "D667-VLF", "fix",
                              "按核验公式词典回填 %s" % ",".join(new), 0,
                              datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                changed += 1
            conn.commit()
            print("备份:", bak, "回填题数:", changed)
        conn.close()


if __name__ == "__main__":
    main()
