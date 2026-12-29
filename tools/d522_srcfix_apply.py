# -*- coding: utf-8 -*-
"""D522 新报两题回源修复：1182287(choice,D,4选项图) / 1182290(fill,2/3,fix图)
用法: python d522_srcfix_apply.py --dry | --apply
"""
import sqlite3, json, os, sys, csv, datetime, shutil

DB=r"E:\jin\netclass\data\app.db"
MEDIA=r"E:\jin\netclass\data\media\16832"
EXPORT=r"E:\jin\netclass\data\export"
EXEMPT={1203066,1202862,1048129,143400,807060}
AT=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
BAK_CSV=os.path.join(EXPORT,"d522_srcfix_bak_20261218.csv")
BAK_TABLE="_srcfix_bak_20261218"

# ---- 修复定稿（答案/解析均取自解析版 PDF，题干取自原卷版 PDF）----
FIX={
 1182287:dict(
   kind="缺选项图回填+题型校正",
   qtype="choice",
   stem="函数 y=−ax+a 与 y=a/x（a≠0）在同一坐标系中的图象可能是（ ）",
   options=["【IMG:fig_16832_q8_A.png】","【IMG:fig_16832_q8_B.png】",
            "【IMG:fig_16832_q8_C.png】","【IMG:fig_16832_q8_D.png】"],
   images=["fig_16832_q8_A.png","fig_16832_q8_B.png","fig_16832_q8_C.png","fig_16832_q8_D.png"],
   answer="D",
   analysis="【分析】根据反比例函数与一次函数的图象特点解答即可。\n【详解】a>0 时，−a<0，y=−ax+a 在一、二、四象限，y=a/x 在一、三象限，无选项符合；a<0 时，−a>0，y=−ax+a 在一、三、四象限，y=a/x（a≠0）在二、四象限，只有 D 符合。\n故选 D。\n【点睛】本题主要考查反比例函数与一次函数的图象性质，关键是由 a 的取值确定函数所在的象限。",
   has_answer=1),
 1182290:dict(
   kind="塌陷补图+答案回填+解析补全",
   qtype="fill",
   stem="若 x/(x+y)=2/5，则 x/y=______．【IMG:fix_1182290.png】",
   options=[],
   images=["fix_1182290.png"],
   answer="2/3",
   analysis="【分析】根据比例的性质对原式变形求解。\n【详解】解：由 x/(x+y)=2/5，得 5x=2(x+y)，即 5x=2x+2y，即 3x=2y，所以 x/y=2/3。\n故答案为：2/3。\n【点睛】本题考查比例的性质，能对原式进行正确变形是解题关键。",
   has_answer=1),
}

def main():
    mode="--apply" if "--apply" in sys.argv else "--dry"
    con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
    cols=[c[1] for c in con.execute("PRAGMA table_info(questions)")]

    # 1) 护栏 + 取现状
    state={}
    for qid,fx in FIX.items():
        r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
        if not r: raise SystemExit(f"[中止] {qid} 不在池")
        d=dict(r); state[qid]=d
        if qid in EXEMPT: raise SystemExit(f"[中止] {qid} 命中豁免")
        g=con.execute("SELECT COUNT(*) FROM golden_truth WHERE qid=?",(qid,)).fetchone()[0]
        a=con.execute("SELECT COUNT(*) FROM answers WHERE question_id=?",(qid,)).fetchone()[0]
        if g or a: raise SystemExit(f"[中止] {qid} 命中 golden={g} answers={a}")
        # 图文件落盘校验
        for fn in fx["images"]:
            fp=os.path.join(MEDIA,fn)
            if not os.path.exists(fp): raise SystemExit(f"[中止] 图缺失 {fp}")
        print(f"[护栏通过] {qid} 在池 非豁免 golden=0 answers=0 图文件齐")

    print("\n==== 预演写入内容 ====")
    for qid,fx in FIX.items():
        print("-"*64); print("qid",qid,"kind",fx["kind"])
        print("  qtype:",state[qid]["qtype"],"->",fx["qtype"])
        print("  stem :",repr(state[qid]["stem"]),"->",repr(fx["stem"]))
        print("  options:",repr(state[qid]["options"]),"->",json.dumps(fx["options"],ensure_ascii=False))
        print("  images :",repr(state[qid]["images"]),"->",json.dumps(fx["images"],ensure_ascii=False))
        print("  answer :",repr(state[qid]["answer"]),"->",repr(fx["answer"]))
        print("  has_answer:",state[qid]["has_answer"],"->",fx["has_answer"])
        print("  analysis->",repr(fx["analysis"]))

    if mode=="--dry":
        print("\n[dry] 未写库。加 --apply 执行备份+写入。"); con.close(); return

    # 2) 库内备份表（全字段 + kind + at）
    con.execute(f"CREATE TABLE IF NOT EXISTS {BAK_TABLE} AS SELECT * FROM questions WHERE 0")
    con.execute(f"ALTER TABLE {BAK_TABLE} ADD COLUMN kind TEXT")
    con.execute(f"ALTER TABLE {BAK_TABLE} ADD COLUMN at TEXT")
    for qid,d in state.items():
        ins={k:d[k] for k in cols}
        ins["kind"]=FIX[qid]["kind"]; ins["at"]=AT
        keys=list(ins.keys()); ph=",".join("?"*len(keys))
        con.execute(f"INSERT INTO {BAK_TABLE} ({','.join(keys)}) VALUES ({ph})",
                    [ins[k] for k in keys])

    # 3) CSV 宽表备份
    with open(BAK_CSV,"w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(["qid","rid","kind","qtype","has_answer","stem","options","answer","analysis","images"])
        for qid,d in state.items():
            w.writerow([qid,d["resource_id"],FIX[qid]["kind"],d["qtype"],d["has_answer"],
                        d["stem"],d["options"],d["answer"],d["analysis"],d["images"]])

    # 4) 写库
    for qid,fx in FIX.items():
        con.execute(
          "UPDATE questions SET qtype=?,stem=?,options=?,images=?,answer=?,analysis=?,has_answer=? WHERE id=?",
          (fx["qtype"],fx["stem"],json.dumps(fx["options"],ensure_ascii=False),
           json.dumps(fx["images"],ensure_ascii=False),fx["answer"],fx["analysis"],
           fx["has_answer"],qid))
    con.commit()

    # 5) 回归
    print("\n==== 回归核验 ====")
    for qid,fx in FIX.items():
        r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone(); d=dict(r)
        print("-"*64); print("qid",qid)
        print("  qtype:",d["qtype"],"answer:",repr(d["answer"]),"has_ans:",d["has_answer"])
        print("  stem:",repr(d["stem"]))
        print("  options:",repr(d["options"]))
        print("  images:",repr(d["images"]))
        # 磁盘一致性
        imgs=json.loads(d["images"]); opts=json.loads(d["options"])
        for fn in imgs:
            assert os.path.exists(os.path.join(MEDIA,fn)), fn
        for o in opts:
            if o.startswith("【IMG:"):
                fn=o[5:-1]; assert os.path.exists(os.path.join(MEDIA,fn)), fn
        print("  磁盘一致性: OK")
    tot=con.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
    print("\n库内总数:",tot)
    g=con.execute("SELECT COUNT(*) FROM golden_truth").fetchone()[0]
    a=con.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
    print("golden:",g,"answers:",a)
    con.close()
    print("\n[apply] 完成。备份表",BAK_TABLE,"CSV",BAK_CSV)

if __name__=="__main__":
    main()
