"""知识库条目语义矫正：逐条对应 17 子系统故障分类，检查 G列“故障类型”。

    python match.py

输出：
    output/需要你核实.xlsx      只放需要人看的内容，先看第一个表“先看这里”
    output/逐条判断明细.xlsx    1034 条逐条结果、分类覆盖等

只读这些文件，不改动它们：
    ../JKL无空值.xlsx、../JKL空值提取.xlsx           知识库条目（合起来就是主表 修改(1).xlsx）
    ../隧道机电17个子系统可能故障分类.xlsx            故障种类
    ../映射表_修改(3).xlsx                           平台 46 种缺陷类型
    ../数据库/隧道/缺陷清单.xlsx                       原工单：按“参考来源”取原文；统计每种设备用过哪些类型
判断规则在 规则.yaml；人工初核结论在 初核.yaml。
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_REVIEW = HERE / "output" / "需要你核实.xlsx"
OUT_DETAIL = HERE / "output" / "逐条判断明细.xlsx"
KB_FILES = [("JKL无空值.xlsx", True), ("JKL空值提取.xlsx", False)]   # True：故障原因、诊断步骤、维修措施三列都填了
GENERIC = {"功能异常", "设备故障", "其它缺陷类型"}
MIN_TICKETS = 30          # 设备人工填写的工单数达到这个数，才用“从没用过某类型”来提示
VERDICTS = ("合适", "保留", "建议改", "待核实", "无法判断", "搁置")
VERDICT_FILL = {"合适": "C6EFCE", "保留": "E2EFDA", "建议改": "FFC7CE", "待核实": "FFEB9C",
                "无法判断": "D9D9D9", "搁置": "EDEDED"}
REF_RE = re.compile(r"缺陷清单\.xlsx｜Sheet1!(\d+)｜缺陷ID (\d+)")
ACTUAL = re.compile(r"现场处置|现场记录|工单记录|明确记录|分别记录")          # 实际发生的处置
HEARSAY = re.compile(r"同类工单参考|可能|手册|待核实|未确认|若")            # 泛泛的列举，不当依据
LOCATION = re.compile(r"\d+[号#]?箱门(旁边|旁|处|边|附近|对面|上方)?|箱门(旁边|旁|处|边|附近|对面)")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def rows_of(path, sheet=None):
    wb = load_workbook(path, read_only=True)
    ws = wb[sheet] if sheet else wb.active
    return list(ws.iter_rows(values_only=True))


def load_classification():
    cls = {}
    for r in rows_of(ROOT / "隧道机电17个子系统可能故障分类.xlsx")[3:]:
        r = [c for c in r if c is not None]
        if len(r) >= 4:
            text = str(r[3]).replace("\u3000", " ").replace("\n", " ")
            cls[r[0]] = (r[1], [k.strip() for k in re.split(r"\d+\.\s*", text) if k.strip()])
    return cls


def load_dictionary():
    return [r[3] for r in rows_of(ROOT / "映射表_修改(3).xlsx", "缺陷类型映射")[1:] if r and r[3]]


def load_tickets():
    rows = rows_of(ROOT / "数据库" / "隧道" / "缺陷清单.xlsx")
    return rows, {k: i for i, k in enumerate(rows[0])}


def ticket_usage(rows, ix):
    usage = defaultdict(Counter)
    for r in rows[1:]:
        if r[ix["专业类型"]] == "机电系统" and r[ix["缺陷类型"]]:
            usage[r[ix["设备类型"]]][r[ix["缺陷类型"]]] += 1
    return usage


def load_kb():
    entries = []
    for name, complete in KB_FILES:
        rows = rows_of(ROOT / name)
        h = rows[0]
        for i, r in enumerate(rows[1:], start=2):
            if not r or not r[0]:
                continue
            d = dict(zip(h, r))
            d["_文件"], d["_行号"] = name, i
            d["_完整"] = complete
            src = "工单" if "缺陷清单" in str(d.get("参考来源") or "") else "资料"
            d["_来源"] = f"{src}，{'三列齐全' if complete else '缺原因/诊断/措施'}"
            entries.append(d)
    return entries


def attach_tickets(entries, rows, ix):
    """按 O列“参考来源”里的行号取原工单，缺陷ID 对不上的不用。"""
    bad = 0
    for d in entries:
        d["_工单"] = []
        for rn, did in REF_RE.findall(str(d.get("参考来源") or "")):
            r = rows[int(rn) - 1] if int(rn) - 1 < len(rows) else None
            if not r or str(r[ix["缺陷ID"]]) != did:
                bad += 1
                continue
            d["_工单"].append({"缺陷ID": did, "描述": str(r[ix["缺陷描述"]] or "").strip(),
                              "其他类型": str(r[ix["其他缺陷类型"]] or "").strip(),
                              "对象": str(r[ix["缺陷对象"]] or "").strip(), "类型": r[ix["缺陷类型"]]})
    return bad


def uniq(xs):
    out = []
    for x in xs:
        if x and x not in out:
            out.append(x)
    return out


def ticket_descs(d):
    return uniq(t["描述"] for t in d["_工单"])


def ticket_text(d):
    """原工单里能用来认故障的文字：描述、其他缺陷类型、缺陷对象（去掉“XX箱门旁”这类位置）。"""
    parts = ticket_descs(d) + uniq(t["其他类型"] for t in d["_工单"]) + uniq(t["对象"] for t in d["_工单"])
    return LOCATION.sub("", "；".join(parts))


def expand(types, xl, special):
    out = []
    for t in types or []:
        for x in (special.get(xl, []) if t == "专类" else [t]):
            if x not in out:
                out.append(x)
    return out


def find(order, text, xl):
    for k in order:
        if k.get("设备") and not re.search(k["设备"], xl or ""):
            continue
        if k.get("排除") and re.search(k["排除"], text):
            continue
        m = re.search(k["关键词"], text)
        if m:
            return k, m.group(0)
    return None, None


def repair_evidence(d, rules):
    """实际做了什么：J列、L列里的现场处置记录，加上原工单原文。"""
    texts = []
    for col, label in (("故障原因", "J列故障原因"), ("维修措施", "L列维修措施")):
        s = str(d.get(col) or "")
        for m in ACTUAL.finditer(s):
            head = max(s.rfind(x, 0, m.start()) for x in "。；;\n") + 1     # 这一句的开头
            if HEARSAY.search(s[head:m.start()]):                          # 同一句前面说了“同类工单参考”等，不算
                continue
            seg = s[m.start():]
            w = HEARSAY.search(seg)
            texts.append((label, seg[:w.start()] if w else seg))
            break
    texts += [("原工单", LOCATION.sub("", t)) for t in ticket_descs(d)]
    hits = []
    for src, s in texts:
        for e in rules["维修依据"]:
            m = re.search(e["关键词"], s)
            if m:
                hits.append({"类型": e["类型"], "说法": m.group(0), "来源": src, "确定": bool(e.get("确定")),
                             "说明": e.get("说明", "")})
    return hits


def manual_count(counts):
    """人工填写的工单数：去掉平台自动上报的离线和机器人判定。"""
    return sum(n for t, n in counts.items() if t not in ("设备离线", "机器人判定异常"))


def judge(d, rules, dictionary, usage, platform_of):
    sub, xl = d["大类编码"], d["小类"]
    name, phen = str(d["故障名称"] or ""), str(d["故障现象"] or "")
    kinds = rules["子系统"].get(sub, [])
    supp = rules["补充类"]
    order = ([k for k in kinds if k.get("优先")] + [s for s in supp if s.get("优先")]
             + [k for k in kinds if not k.get("优先")] + [s for s in supp if not s.get("优先") and not s.get("笼统")])
    vague = [s for s in supp if s.get("笼统")]

    k = hit = where = None
    for lst, text, label in ((order, name, "H列名称"), (order, phen, "I列现象"), (order, ticket_text(d), "原工单"),
                             (vague, name, "H列名称"), (vague, phen, "I列现象")):
        k, hit = find(lst, text, xl)
        if k:
            where = label
            break

    res = {"子系统故障": "（规则没认出）", "故障来源": "", "依据": "", "把握": "低", "建议类型": "", "可能类型": [],
           "判断": "无法判断", "理由": [], "核实": "", "规则": "", "归属疑问": "", "应属小类": "",
           "平台存疑": "", "维修依据": [], "笼统": True}
    if not k:
        res["核实"] = "规则没认出这条是什么故障"
        return res

    # 内容说的不是这个设备本身时，按应属的设备判断类型
    xl_eff, notes = xl, []
    for a in rules.get("设备归属", []):
        if re.search(a["设备"], xl or "") and re.search(a["名称"], name):
            xl_eff = a.get("应属小类") or xl
            res["应属小类"] = a.get("应属小类", "")
            notes.append(a["说明"])
            break
    if k.get("归属疑问"):
        notes.append(k["归属疑问"])

    special = rules["设备专类"]
    # 平台设备：设备没改归属时用条目自己的（同一小类可能对应几种平台设备，如变压器→高压/低压变压器）
    dev = (platform_of.get(xl_eff) if xl_eff != xl else None) or d.get("平台设备小类（含候选）") or platform_of.get(xl)
    res["平台设备"] = dev
    counts = usage.get(dev, Counter())
    n_manual = manual_count(counts)
    known = n_manual >= MIN_TICKETS
    used = (lambda t: counts.get(t, 0) > 0) if known else (lambda t: True)
    orig = d["故障类型"]
    extra = {x["类型"]: x.get("说明", "") for x in rules.get("字典补充", [])}

    vague_hit = bool(k.get("笼统"))
    from_ticket = where == "原工单"
    res["笼统"] = vague_hit or from_ticket          # H列、I列本身看不出具体故障
    res["子系统故障"] = k.get("故障") or k.get("名称")
    res["故障来源"] = ("补充类" if "名称" in k else ("分类未列" if k.get("分类未列") else "17子系统分类"))
    res["依据"] = f"{where}含“{hit}”"
    res["把握"] = "低" if vague_hit else ("中" if (where != "H列名称" or k.get("把握") == "中") else "高")
    res["规则"] = k.get("规则", "")
    res["归属疑问"] = "；".join(notes)

    pref, acc = expand(k.get("首选"), xl_eff, special), expand(k.get("可接受"), xl_eff, special)
    possible = [t for t in uniq(pref + acc) if t in dictionary]
    acc_plain = [t for t in (k.get("可接受") or []) if t != "专类"]   # 回退时不用专属类型，免得语义不相关
    cand = [t for t in pref if t in dictionary]
    sugg = (next((t for t in cand if used(t)), None)
            or next((t for t in acc_plain if t in dictionary and used(t)), None))
    if not sugg:
        sugg = cand[0] if cand else next((t for t in acc if t in dictionary), "设备故障")

    ev = repair_evidence(d, rules)
    res["维修依据"] = ev
    ev_types = [[t for t in expand(h["类型"], xl_eff, special) if t in dictionary] for h in ev]
    ev_flat = uniq(t for ts in ev_types for t in ts)
    strong = [set(ts) for h, ts in zip(ev, ev_types) if h["确定"] and ts]
    ev_text = "、".join(uniq(f"{h['说法']}（{h['来源']}）" for h in ev))
    multi = bool(k.get("多因")) or res["笼统"]

    weak = False
    if k.get("搁置"):
        v, sugg = "搁置", orig
        res["理由"].append("按你的意见搁置，保留原类型")
    elif orig in extra:
        v, sugg = "保留", orig
        res["理由"].append(f"“{orig}”不在映射表的字典里，但平台在用（{extra[orig]}），保留")
    elif orig not in dictionary:
        v = "建议改"
        sugg = next((t for t in ev_flat if used(t)), sugg)
        res["理由"].append(f"“{orig}”不在平台 46 种缺陷类型里，智能体按平台类型查不到")
    elif multi and ev_flat:
        if orig in ev_flat:
            v, sugg = "合适", orig
            res["理由"].append(f"维修内容 {ev_text} 支持原类型")
        elif strong and set.intersection(*strong):
            common = set.intersection(*strong)
            v = "建议改"
            sugg = next((t for t in ev_flat if t in common and used(t)), next(t for t in ev_flat if t in common))
            res["理由"].append(f"维修内容是 {ev_text}，说明原因在这里，指向“{sugg}”")
        elif strong:
            v, weak = "待核实", True
            sugg = ev_flat[0]
            res["理由"].append(f"几张工单的处置不同：{ev_text}，可能是 {'、'.join(ev_flat)}")
        elif orig in possible:
            v, sugg = "保留", orig
            res["理由"].append(f"维修内容 {ev_text} 说明不了原因，保留原类型")
        else:
            v, weak = "待核实", True
            sugg = next((t for t in ev_flat if used(t)), ev_flat[0])
            res["理由"].append(f"原类型和内容对不上；维修内容 {ev_text}，可能是 {'、'.join(ev_flat)}")
    elif multi and not vague_hit:
        if orig in possible:
            v, sugg = ("合适" if orig in pref else "保留"), orig
            res["理由"].append(f"同一现象可能由几种原因造成（{'、'.join(possible)}），没有维修记录说明是哪一种，原类型是其中之一，不改")
        else:
            v, weak = "待核实", True
            res["理由"].append(f"原类型和内容对不上，可能是 {'、'.join(possible)}；没有维修记录可依据")
    elif orig == sugg:
        v = "合适"
    elif orig in pref or orig in acc:
        v = "保留"
        if not vague_hit:
            res["理由"].append(f"“{orig}”说得通，也可以用“{sugg}”")
    elif vague_hit:
        v = "无法判断"
    else:
        v = "建议改"
        res["理由"].append(f"内容是“{res['子系统故障']}”，和“{orig}”对不上")
        if where != "H列名称":
            v, weak = "待核实", True
            res["理由"].append(f"只从{where}对上，证据弱")
    if not multi and v in ("合适", "保留") and strong and orig not in ev_flat and set.intersection(*strong):
        common = set.intersection(*strong)
        v, weak = "待核实", True
        sugg = next((t for t in ev_flat if t in common and used(t)), next(t for t in ev_flat if t in common))
        res["理由"].append(f"维修内容是 {ev_text}，指向“{sugg}”，和原类型不同；按现象原类型也说得通")
    if vague_hit and v in ("合适", "保留") and orig in GENERIC and not ev_flat:
        v = "无法判断"
    if vague_hit and not ev_flat:
        res["理由"].append("H列名称、I列现象和原工单都很笼统，看不出具体故障")
    if from_ticket:
        res["理由"].append(f"H列、I列看不出具体故障，原工单补出：{hit}")

    if v in ("合适", "保留", "搁置"):
        sugg = orig
    res["建议类型"] = sugg
    res["可能类型"] = [t for t in uniq(possible + ev_flat) if t != orig]
    if v == "建议改" and known and not used(sugg):
        res["理由"].append(f"这种设备的工单里也没用过“{sugg}”，没找到更合适的已用类型")
    if known and orig in dictionary and counts.get(orig, 0) == 0 and v in ("合适", "保留", "搁置"):
        res["平台存疑"] = f"{dev}人工填写的 {n_manual} 张工单从没用过“{orig}”"
    res["判断"] = v

    if v == "建议改":
        res["核实"] = f"G列“{orig}”改成“{sugg}”对不对"
    elif v == "待核实":
        alts = "、".join(t for t in uniq([sugg] + res["可能类型"]) if t != orig)
        res["核实"] = f"G列保留“{orig}”，还是改成 {alts}" + ("（证据弱）" if weak else "")
    elif v == "无法判断":
        res["核实"] = "描述笼统，原工单也没补出信息：保留、删除，还是另找资料补"
    if res["应属小类"]:
        res["核实"] = "；".join(x for x in (res["核实"], f"E列小类“{xl}”是不是应为“{res['应属小类']}”") if x)
    elif res["归属疑问"]:
        res["核实"] = "；".join(x for x in (res["核实"], "E列小类：" + res["归属疑问"]) if x)
    return res


# ---------------------------------------------------------------- 输出

def style(ws, widths, wrap_cols=()):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=c.column in wrap_cols, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions


def sheet(wb, title, header, rows, widths, wrap_cols=(), verdict_col=None, fill_col=None):
    ws = wb.create_sheet(title)
    ws.append(header)
    for r in rows:
        ws.append(r)
    style(ws, widths, wrap_cols)
    if verdict_col:
        for row in ws.iter_rows(min_row=2):
            color = VERDICT_FILL.get(row[verdict_col - 1].value)
            if color:
                row[verdict_col - 1].fill = PatternFill("solid", fgColor=color)
    if fill_col:   # 给人填的列标黄
        for row in ws.iter_rows(min_row=1):
            for c in fill_col:
                row[c - 1].fill = PatternFill("solid", fgColor="FFF2CC")
    return ws


def text_sheet(wb, title, lines, width_b=110):
    ws = wb.create_sheet(title)
    for r in lines:
        ws.append(r)
    ws["A1"].font = Font(bold=True, size=13)
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = width_b
    for row in ws.iter_rows(min_row=2):
        row[0].font = Font(bold=True)
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    return ws


GLOSSARY = [
    ["名词对照（都指知识库主表的列）", ""],
    ["E列 小类", "设备，例如 光电标志、排水泵、消火栓。"],
    ["G列 故障类型", "平台的缺陷类型，只能从平台 46 种里选，例如 电源故障、功能异常、部件连接异常、外观异常、泵组故障。这次核实的就是这一列。"],
    ["H列 故障名称", "这条知识说的是什么故障，例如“疏散指示灯不亮”“雨淋阀泄漏”。"],
    ["I列 故障现象", "看到了什么，例如“疏散指示灯未点亮，无法提供发光指示”。"],
    ["J列 故障原因 / K列 诊断步骤 / L列 维修措施", "这三列里写了“现场处置”“工单记录”的，是实际发生过的处置，用来判断原因；写“同类工单参考”“可能原因”“手册”的只是可能性列举，不当依据。"],
    ["O列 参考来源", "工单来的条目写着“缺陷清单.xlsx｜Sheet1!行号｜缺陷ID”，按它回原工单取原文。"],
    ["17子系统故障", "《隧道机电17个子系统可能故障分类》里列的故障种类，例如“排水泵无法启动”。它和 G列 不是一回事：一种故障可以对应几种 G列 类型。"],
    ["维修依据", "从 J列/L列 的现场处置记录和原工单原文里找到的实际处置，例如“更换保险丝”说明是电源，“紧固线头”说明是接线。"],
]


def main():
    rules = yaml.safe_load((HERE / "规则.yaml").read_text(encoding="utf-8"))
    notes_file = HERE / "初核.yaml"
    review = yaml.safe_load(notes_file.read_text(encoding="utf-8")) if notes_file.exists() else {}
    cls = load_classification()
    base_dict = load_dictionary()
    dictionary = base_dict + [x["类型"] for x in rules.get("字典补充", [])]
    trows, tix = load_tickets()
    usage = ticket_usage(trows, tix)
    entries = load_kb()
    bad_refs = attach_tickets(entries, trows, tix)

    for sub, kinds in rules["子系统"].items():
        for k in kinds:
            if not k.get("分类未列") and k["故障"] not in cls.get(sub, ("", []))[1]:
                print(f"警告：{sub} 的“{k['故障']}”不在17子系统分类里")

    platform_of = {}
    for d in entries:
        if d.get("平台设备小类（含候选）"):
            platform_of.setdefault(d["小类"], d["平台设备小类（含候选）"])
    for d in entries:
        d["_判"] = judge(d, rules, dictionary, usage, platform_of)

    # 初核：编号 -> (结论, 理由)；补现象：编号 -> (I列补充, 结论)
    def ids_of(n):
        return n["编号"] if isinstance(n["编号"], list) else [x for x in re.split(r"[、,，\s]+", str(n["编号"])) if x]
    note_of, fill_of = {}, {}
    for n in review.get("条目") or []:
        for i in ids_of(n):
            note_of[i] = (n["结论"], n.get("理由", ""))
    for n in review.get("补现象") or []:
        for i in ids_of(n):
            fill_of[i] = (n["I列补充"], n.get("结论", ""))
    by_id = {str(d["编号"]): d for d in entries}
    dup_ids = sorted(i for i, n in Counter(str(d["编号"]) for d in entries).items() if n > 1)
    if dup_ids:
        print(f"注意：{len(dup_ids)} 个编号重复：", "、".join(dup_ids))
    clash = [i for i in list(note_of) + list(fill_of) if i in dup_ids]
    if clash:
        print("警告：初核.yaml 用到了重复的编号，结论可能挂错条目：", clash)
    unknown = [i for i in list(note_of) + list(fill_of) if i not in by_id]
    for p in review.get("原则问题") or []:
        if isinstance(p.get("涉及"), list):
            unknown += [i for i in p["涉及"] if i not in by_id]
    if unknown:
        print("警告：初核.yaml 里这些编号不存在：", unknown)

    def dev_usage(d):
        c = usage.get(d.get("平台设备小类（含候选）"), Counter())
        return "；".join(f"{t} {n}" for t, n in c.most_common(6)) if c else "（工单里没有这种设备）"

    def ev_str(j):
        return "；".join(uniq(f"{h['说法']}（{h['来源']}）→{'/'.join(h['类型'])}" for h in j["维修依据"]))

    def tk_str(d, n=4, w=70):
        ds = ticket_descs(d)
        s = "｜".join(x[:w] for x in ds[:n])
        return s + (f"｜…共 {len(ds)} 种写法" if len(ds) > n else "")

    verdicts = Counter(d["_判"]["判断"] for d in entries)

    # =================================================== 文件一：需要你核实
    wb = Workbook()
    wb.remove(wb.active)

    # ---- 需要人看的条目，同样情况合并成一行
    def bucket(d):
        j = d["_判"]
        if j["判断"] == "建议改":
            return "建议改"
        if j["判断"] == "待核实":
            return "待核实"
        if j["应属小类"] or j["归属疑问"]:
            return "E列小类可能挂错"
        return None

    groups = defaultdict(list)
    for d in entries:
        b = bucket(d)
        if b and not d["_判"]["笼统"]:
            j = d["_判"]
            groups[(b, d["大类"], d["小类"], d["故障名称"], d["故障类型"], j["建议类型"], j["核实"])].append(d)
    mine, yours = [], []
    for p in review.get("原则问题") or []:
        inv = p.get("涉及")
        inv_s = "、".join(inv) if isinstance(inv, list) else str(inv or "")
        yours.append([f"原则问题 {p['编号']}", "", "", inv_s, len(inv) if isinstance(inv, list) else "", "", "", "", "", "",
                      "", "", p["问题"], "", "需要你定", p["我的意见"], "", ""])
    for (b, sub, xl, name, orig, sugg, ask), ds in sorted(groups.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        j = ds[0]["_判"]
        ids = [str(d["编号"]) for d in ds]
        notes = uniq(note_of.get(i) for i in ids)
        concl, why = (notes[0] if len(notes) == 1 and notes[0] else ("", ""))
        row = [b, sub, xl, "、".join(ids), len(ds), name, str(ds[0]["故障现象"] or "")[:120], orig,
               sugg if b != "E列小类可能挂错" else "", "、".join(j["可能类型"][:5]), ev_str(j), tk_str(ds[0]),
               ask, "；".join(j["理由"]), concl, why, "", ""]
        (yours if (not concl or concl.startswith("需要你定")) else mine).append(row)
    n_open = sum(1 for r in yours if not str(r[0]).startswith("原则问题"))
    head = ["类别", "子系统", "E列 小类", "编号", "条数", "H列 故障名称", "I列 故障现象", "G列 现在的类型",
            "建议 G列", "也可能是", "维修依据（实际处置）", "原工单原文", "要看什么", "程序给的理由",
            "我的初核", "初核理由", "你的结论", "你的备注"]
    widths = [12, 12, 12, 16, 5, 20, 30, 13, 13, 18, 30, 34, 30, 34, 14, 34, 14, 18]
    wraps = (4, 6, 7, 10, 11, 12, 13, 14, 16)

    # ---- R8：回原工单补现象
    r8 = []
    for d in entries:
        j = d["_判"]
        if not j["笼统"]:
            continue
        i = str(d["编号"])
        others = uniq(t["其他类型"] for t in d["_工单"] if t["其他类型"] and t["其他类型"] not in ticket_descs(d))
        objs = uniq(t["对象"] for t in d["_工单"])
        info = []
        if j["依据"].startswith("原工单"):
            info.append(f"认出故障：{j['子系统故障']}（{j['依据']}）")
        if j["维修依据"]:
            info.append("维修或原因线索：" + "、".join(uniq(h["说法"] for h in j["维修依据"])))
        if others:
            info.append("其他缺陷类型：" + "；".join(others))
        fill, concl = fill_of.get(i, ("", ""))
        if not concl:
            concl = note_of.get(i, ("", ""))[0]
        if not concl and not fill:
            concl = ("原工单也只写了“故障”，补不出现象（见原则问题 P2）" if d["_工单"]
                     else "没有原工单可查（见原则问题 P2）")
        r8.append([i, d["大类"], d["小类"], d["故障名称"], str(d["故障现象"] or "")[:100], d["故障类型"],
                   len(d["_工单"]), tk_str(d, n=6, w=90), "；".join(others), "；".join(objs[:4]),
                   "；".join(info) or "（没有新信息）", j["判断"], j["建议类型"] if j["判断"] in ("建议改", "待核实") else "",
                   fill, concl, "", ""])
    r8.sort(key=lambda r: (not r[13], r[1], r[2]))

    # ---- 平台能不能选：设备 × 类型
    plat = defaultdict(list)
    for d in entries:
        if d["_判"]["平台存疑"]:
            plat[(d["_判"]["平台设备"], d["故障类型"])].append(d)
    prow = []
    special = rules["设备专类"]
    for (dev, t), ds in sorted(plat.items(), key=lambda x: -len(x[1])):
        c = usage.get(dev, Counter())
        hint = ("是这种设备的专属类型，平台按理应该能选" if t in special.get(ds[0]["小类"], [])
                else "通用类型，这种设备一次都没用过，可能选不到")
        prow.append([dev, t, len(ds), "、".join(str(d["编号"]) for d in ds)[:200],
                     "、".join(uniq(str(d["故障名称"]) for d in ds))[:160], manual_count(c),
                     "；".join(f"{x} {n}" for x, n in c.most_common(8)), hint, "", ""])

    n_mine_change = sum(1 for r in mine if r[0] == "建议改")
    lines = [["知识库 G列“故障类型”核实（第二遍）"], [""]] + GLOSSARY + [
        [""], ["这次怎么判断的", ""],
        ["原则", "G列 只在有明确依据时才建议改：原类型不在平台 46 种字典里；或者 J列/L列 的现场处置、原工单原文说明了原因（例如换保险丝→电源故障，紧固线头→部件连接异常）。同一现象可能由几种原因造成、又没有维修记录的，保留原类型，在“也可能是”里列出其他可能。"],
        ["R1、R2、R4、R7", "按你的意见不再统一归类，逐条看维修内容。"],
        ["R3", "搁置，保留原类型。另外发现：原工单里“电源有输出，主机无反应”出现 108 次、全部标电源故障，像是平台在电源故障下预设的选项。"],
        ["R5、R6", "需要和老师商量，见表“5 给老师的问题”。"],
        ["R8", "已回原工单取原文，见表“4 原工单补现象”。"],
        [""], ["表格怎么用", ""],
        ["1 需要你定", f"{len(yours) - n_open} 个原则问题" + (f"，加 {n_open} 行我定不了的条目" if n_open else "（逐条的我都初核过了，没有剩下定不了的）") + "。每个原则问题一次拍板影响很多条，“初核理由”列是我的意见。在“你的结论”列填：同意 / 不同意 / 你的做法。"],
        ["2 我已核实", f"{len(mine)} 行（其中建议改 {n_mine_change} 行）。我逐条看过、能下结论的，结论在“我的初核”列。你扫一眼，不同意的在“你的结论”列写出来就行。"],
        ["3 平台能不能选", f"{len(prow)} 行。G列 类型语义上没错，但这种设备人工填写的工单从没用过它（人工填写 ≥{MIN_TICKETS} 张才提示），平台上可能选不到。这要问平台或老师，一种设备问一次。"],
        ["4 原工单补现象", f"{len(r8)} 行。H列、I列 笼统的条目，回原工单取的原文。能补出信息的 {sum(1 for r in r8 if r[13])} 条排在最前，我写了“可补进 I列 的文字”；其余原工单也只写了“X号泵故障”“中控平台接收到设备故障信号”，补不出，怎么处理见原则问题 P2。"],
        ["5 给老师的问题", "R5、R6 的具体解释和例子。"],
        [""], ["全部结果", f"每条的判断在 output/逐条判断明细.xlsx。共 {len(entries)} 条：" + "；".join(f"{k} {verdicts.get(k, 0)}" for k in VERDICTS)],
        ["原文件", "JKL无空值.xlsx、JKL空值提取.xlsx、主表一个字没改。两份 JKL 表和主表逐格比对完全一致。"],
        ["编号重复", (f"主表有 {len(dup_ids)} 个编号各用了两次（{'、'.join(dup_ids)}），见原则问题 P6。明细表里用“文件 + 行号”区分。" if dup_ids else "没有重复编号。")],
    ]
    text_sheet(wb, "先看这里", lines)
    sheet(wb, "1 需要你定", head, yours, widths, wraps, fill_col=(17, 18))
    sheet(wb, "2 我已核实", head, mine, widths, wraps, fill_col=(17, 18))
    sheet(wb, "3 平台能不能选",
          ["平台设备", "G列 类型", "条数", "编号", "H列 故障名称", "这种设备人工填写的工单数", "这种设备工单里用过的类型（前 8）",
           "我的看法", "平台上能不能选（请填）", "备注"],
          prow, [12, 14, 5, 30, 40, 10, 50, 26, 14, 20], wrap_cols=(4, 5, 7, 8), fill_col=(9, 10))
    sheet(wb, "4 原工单补现象",
          ["编号", "子系统", "E列 小类", "H列 故障名称", "I列 故障现象（现在）", "G列 类型", "原工单数", "原工单原文（去重）",
           "原工单“其他缺陷类型”", "原工单“缺陷对象”", "程序找到的信息", "程序判断", "程序建议 G列",
           "可补进 I列 的文字（我写的建议）", "我的初核", "你的结论", "你的备注"],
          r8, [12, 10, 12, 18, 26, 12, 6, 50, 16, 16, 28, 9, 12, 36, 30, 14, 18],
          wrap_cols=(4, 5, 8, 9, 10, 11, 14, 15), verdict_col=12, fill_col=(16, 17))
    teacher_sheet(wb, entries, dictionary, base_dict, rules, note_of)
    OUT_REVIEW.parent.mkdir(exist_ok=True)
    wb.save(OUT_REVIEW)

    # =================================================== 文件二：逐条判断明细
    wb = Workbook()
    wb.remove(wb.active)
    text_sheet(wb, "说明", [["知识库 G列“故障类型”逐条判断（第二遍）"], [""]] + GLOSSARY + [
        [""], ["判断结果", "合适：原类型对得上，或维修内容支持原类型。保留：原类型说得通（同一现象可能有几种原因，或另有类型也行），不改。建议改：原类型不在平台字典里，或维修内容/名称明确指向别的类型。待核实：可能该改，但证据弱或几张工单说法不同。无法判断：描述笼统，原工单也没补出信息。搁置：按人工意见暂不处理。"],
        ["把握", "高：H列名称直接对上。中：从 I列现象或原工单对上，或对应关系是近似的。低：描述笼统。"],
        ["故障来源", "17子系统分类：分类里有这种故障。分类未列：是具体故障，但分类里没有。补充类：外观、接线、失电、离线、渗漏等各子系统通用的问题；描述笼统也放在这里。"],
        ["平台存疑", "这种设备人工填写的工单从没用过原类型，平台上可能选不到。只提示，不影响判断。"],
        ["原工单", f"按 O列 参考来源取原工单，缺陷ID 对不上的不用（这次对不上 {bad_refs} 个）。原工单的“原缺陷描述”“处理情况”“备注”“缺陷特征指标”在这些工单里都是空的，能用的只有 缺陷描述、其他缺陷类型、缺陷对象。"],
        ["结果汇总", "；".join(f"{k} {verdicts.get(k, 0)}" for k in VERDICTS)],
    ])
    rows = []
    for rid, r in rules["待定规则"].items():
        hits = [d for d in entries if d["_判"]["规则"] == rid]
        if rid == "R5":
            hits = [d for d in entries if d["故障类型"] not in dictionary]
        if rid == "R6":
            hits = [d for d in entries if d["_判"]["故障来源"] == "补充类" and d["_判"]["子系统故障"] != "描述笼统"]
        if rid == "R8":
            hits = [d for d in entries if d["_判"]["笼统"]]
        rows.append([rid, r["状态"], r["说明"], len(hits), "；".join(f"{v} {n}" for v, n in Counter(d["_判"]["判断"] for d in hits).most_common())])
    sheet(wb, "待定规则", ["编号", "状态", "说明", "影响条数", "这些条目的判断"], rows, [6, 14, 80, 8, 30], wrap_cols=(3, 5))

    rows = []
    for d in entries:
        j = d["_判"]
        i = str(d["编号"])
        concl, why = note_of.get(i, ("", ""))
        rows.append([d["_文件"], d["_行号"], i, d["_来源"], d["大类"], d["小类"], d.get("平台设备小类（含候选）") or "",
                     d["故障名称"], str(d["故障现象"] or "")[:200], d["故障类型"], j["子系统故障"], j["故障来源"], j["依据"],
                     j["把握"], ev_str(j), tk_str(d, n=3, w=60), j["判断"], j["建议类型"], "、".join(j["可能类型"][:5]),
                     "；".join(j["理由"]), j["平台存疑"], j["核实"], j["规则"], concl, why])
    sheet(wb, "逐条判断",
          ["文件", "行号", "编号", "条目来源", "子系统", "E列 小类", "平台设备", "H列 故障名称", "I列 故障现象", "G列 类型",
           "对应的17子系统故障", "故障来源", "依据", "把握", "维修依据", "原工单原文", "判断", "建议 G列", "也可能是",
           "理由", "平台存疑", "要看什么", "相关规则", "我的初核", "初核理由"],
          rows, [14, 5, 13, 8, 12, 12, 12, 22, 34, 13, 18, 10, 16, 5, 28, 34, 8, 13, 18, 40, 26, 30, 6, 14, 30],
          wrap_cols=(8, 9, 15, 16, 19, 20, 21, 22, 25), verdict_col=17)

    change = Counter((d["故障类型"], d["_判"]["建议类型"]) for d in entries
                     if d["_判"]["判断"] in ("建议改", "待核实") and d["故障类型"] != d["_判"]["建议类型"])
    sheet(wb, "类型变更汇总", ["G列 现在", "建议 G列", "条数（建议改 + 待核实）"],
          [[o, s, n] for (o, s), n in change.most_common()], [22, 22, 12])

    cnt = defaultdict(Counter)
    for d in entries:
        cnt[(d["大类编码"], d["_判"]["子系统故障"])]["完整" if d["_完整"] else "不完整"] += 1
    rows = []
    for code, (sname, kinds) in cls.items():
        for k in kinds:
            c = cnt.get((code, k), Counter())
            rows.append([code, sname, "17子系统分类", k, c["完整"], c["不完整"], "没有完整方案" if c["完整"] == 0 else ""])
        for k in rules["子系统"].get(code, []):
            if k.get("分类未列"):
                c = cnt.get((code, k["故障"]), Counter())
                if sum(c.values()):
                    rows.append([code, sname, "分类未列", k["故障"], c["完整"], c["不完整"], "可考虑补进分类"])
        for s in rules["补充类"]:
            c = cnt.get((code, s["名称"]), Counter())
            if sum(c.values()):
                rows.append([code, sname, "补充类", s["名称"], c["完整"], c["不完整"], ""])
    ws = sheet(wb, "分类覆盖", ["代码", "子系统", "故障来源", "故障", "三列齐全的条目数", "缺原因/诊断/措施的条目数", "提示"], rows,
               [6, 18, 12, 26, 10, 12, 16])
    for row in ws.iter_rows(min_row=2):
        if row[6].value == "没有完整方案":
            row[6].fill = PatternFill("solid", fgColor="FFC7CE")
    wb.save(OUT_DETAIL)

    print(f"已生成：{OUT_REVIEW}\n        {OUT_DETAIL}")
    print("判断：", {k: verdicts.get(k, 0) for k in VERDICTS})
    print("原工单 缺陷ID 对不上：", bad_refs)
    print(f"需要你定 {len(yours)} 行；我已核实 {len(mine)} 行；平台能不能选 {len(prow)} 行；原工单补现象 {len(r8)} 行")
    print("需要你定里没有初核的条目：", n_open, "；补现象写了建议的：", sum(1 for r in r8 if r[13]))


def teacher_sheet(wb, entries, dictionary, base_dict, rules, note_of):
    """R5、R6：给老师的问题，写具体。"""
    extra = [x["类型"] for x in rules.get("字典补充", [])]
    lines = [["R5、R6：需要和老师商量的两个问题"], [""]]
    # R5
    r5 = defaultdict(list)
    for d in entries:
        if d["故障类型"] not in base_dict:
            r5[d["故障类型"]].append(d)
    n_gone = sum(len(v) for t, v in r5.items() if t not in extra)
    lines += [
        ["R5 是什么", "G列“故障类型”要和平台对得上：平台建工单时，类型只能从下拉列表里选；智能体拿到工单后，按“设备 + 类型”去知识库找方案。"
                     f"知识库 G列 里有 {len(r5)} 种类型不在映射表的 46 种字典里，类型对不上，这些条目就找不到。"],
        ["回原工单查的结果", f"其中 {len(r5) - len([t for t in r5 if t in extra])} 种（{n_gone} 条）在 4.5 万张工单里一次都没出现过，平台上应该没有这些类型，"
                          "可能是整理知识库时自己起的名字。“机器人判定异常”在机电工单里用了 9709 次（低压开关柜、馈电开关、风机控制柜、变压器、直流屏等的机器人巡检自动上报），平台确实有，是映射表的字典漏了。"],
    ]
    for t, ds in sorted(r5.items(), key=lambda x: (x[0] in extra, -len(x[1]))):
        items = []
        for d in ds:
            i = str(d["编号"])
            concl = note_of.get(i, ("", ""))[0] or ("保留" if t in extra else "程序建议改为" + d["_判"]["建议类型"])
            items.append(f"{i} {d['小类']}：{d['故障名称']} → {concl}")
        lines.append([f"“{t}” {len(ds)} 条" + ("（平台在用）" if t in extra else "（平台上没有）"), "\n".join(items)])
    lines += [["要老师定的", "（1）这 5 种平台上没有的类型，同意按上面的结论改成字典里的类型吗？（2）它们是不是来自别的平台或旧版字典、以后会加进来？会加就先保留。"
                            "（3）“机器人判定异常”同意保留，并请把它补进映射表的字典吗？"], [""]]
    # R6
    r6, r6ex = defaultdict(Counter), defaultdict(Counter)
    for d in entries:
        j = d["_判"]
        if j["故障来源"] == "补充类" and j["子系统故障"] != "描述笼统":
            r6[j["子系统故障"]][d["大类"]] += 1
            r6ex[j["子系统故障"]][f"{d['小类']}：{d['故障名称']}"] += 1
    total = sum(sum(c.values()) for c in r6.values())
    lines += [["R6 是什么", "《17子系统可能故障分类》每个子系统只列了专业故障，例如排水子系统列了“排水泵无法启动”“泵体堵塞”“液位检测偏差”。"
                           f"它没有列外观损坏、接线松脱、设备失电、通信离线、渗漏这类各子系统都会有的问题。但知识库里有 {total} 条属于这类，在分类里找不到位置，统计“分类覆盖”时只能另算。"]]
    for k, c in sorted(r6.items(), key=lambda x: -sum(x[1].values())):
        ex = "、".join(x for x, _ in r6ex[k].most_common(6))
        lines.append([f"{k} {sum(c.values())} 条", f"分布：{'、'.join(f'{s} {n}' for s, n in c.most_common(6))}\n例子：{ex}"])
    lines += [["要老师定的", "（1）分类里加一个“各子系统通用故障”部分，放这几类？（2）还是在每个子系统下面分别补？（3）还是分类只管专业故障，这些条目不归进分类？这个决定只影响分类覆盖怎么统计，不影响 G列。"],
              ["相关的另一个发现", "原工单里有 19.1%（2776/14516 张人工填写的机电工单）标的是“其它缺陷类型”，知识库里一条这种类型都没有。这些工单多半也是外观、接线这类问题，说明平台的 46 种类型本身也缺通用类。"]]
    text_sheet(wb, "5 给老师的问题", lines)


if __name__ == "__main__":
    main()
