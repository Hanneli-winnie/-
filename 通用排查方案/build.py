"""把 方案.yaml 生成为 Excel 草稿，并用工单统计每条方案能匹配多少张工单。

    python build.py                 # 输出 output/通用排查方案_草稿.xlsx

方案内容只来自 方案.yaml（依据规范和隧道手册）；工单只用于统计表现出现的次数，不参与方案内容。
统计口径与之前的测算一致：机电系统工单，排除“机器人巡检”和“系统导入”两个来源。
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).resolve().parent
TICKETS = HERE.parent / "数据库" / "隧道" / "缺陷清单.xlsx"
OUT = HERE / "output" / "通用排查方案_草稿.xlsx"
EXCLUDE_SOURCES = {"机器人巡检", "系统导入"}

HEADER_FILL = PatternFill("solid", fgColor="DDEBF7")
LEVEL_FILL = {"充分": "C6EFCE", "一般": "FFEB9C", "较少": "FFC7CE"}


def numbered(items) -> str:
    if isinstance(items, str):
        return items
    return "\n".join(f"{i}）{x}" for i, x in enumerate(items, 1))


def short_name(full: str) -> str:
    """来源简称：书名号整体保留（书名里可能有括号），去掉后面括号里的发布信息。"""
    end = full.find("》")
    if end < 0:
        return full.split("（")[0]
    rest = full[end + 1:].split("（")[0]
    if rest.startswith("第"):      # 章节写在“位置”里，这里不重复
        rest = ""
    return full[:end + 1] + rest


def load_tickets():
    ws = load_workbook(TICKETS, read_only=True).active
    rows = ws.iter_rows(values_only=True)
    head = next(rows)
    ix = {k: i for i, k in enumerate(head)}
    out = []
    for r in rows:
        if r[ix["专业类型"]] != "机电系统" or r[ix["缺陷来源"]] in EXCLUDE_SOURCES:
            continue
        out.append({"设备类型": r[ix["设备类型"]] or "", "缺陷类型": r[ix["缺陷类型"]] or "",
                    "缺陷描述": (r[ix["缺陷描述"]] or "").strip()})
    return out


def match_plan(desc: str, order: list[str], plans: dict) -> str | None:
    for pid in order:
        pat = plans[pid].get("表现关键词")
        if pat and re.search(pat, desc):
            return pid
    return None


def sheet(wb, title, headers, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font, c.fill = Font(bold=True), HEADER_FILL
    wrap = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = wrap
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def main():
    cfg = yaml.safe_load((HERE / "方案.yaml").read_text(encoding="utf-8"))
    src_name = cfg["sources"]
    plans = {p["id"]: p for p in cfg["plans"]}
    top3, access = cfg["top3"], cfg["access"]
    dev_access = {d: g for g, v in access.items() for d in v["设备"]}

    tickets = load_tickets()
    n_all = len(tickets)
    by_type = defaultdict(list)
    for t in tickets:
        by_type[t["缺陷类型"]].append(t)

    # 每张工单落到哪个“条件”（接入方式或匹配到的表现）
    cond_count = Counter()
    plan_hits = Counter()
    unmatched = defaultdict(Counter)
    dev_offline = Counter(t["设备类型"] for t in by_type["设备离线"])
    for t in by_type["设备离线"]:
        cond_count[("设备离线", dev_access.get(t["设备类型"], "未分类"))] += 1
    for typ in ("电源故障", "外观异常"):
        for t in by_type[typ]:
            pid = match_plan(t["缺陷描述"], top3["match_order"][typ], plans)
            cond_count[(typ, pid or "未匹配")] += 1
            if pid:
                plan_hits[pid] += 1
            else:
                unmatched[typ][re.sub(r"[A-Za-z0-9\-~#_.、，,。；;（）()：:/\s+]+", "", t["缺陷描述"])] += 1
    wb = Workbook()
    wb.remove(wb.active)

    # 1. 说明
    n3 = sum(len(by_type[k]) for k in ("设备离线", "电源故障", "外观异常"))
    lines = [
        ["通用排查方案（草稿，全部待审核）"],
        [""],
        ["用途", "知识库里没有“该设备 + 该故障类型”的专用方案时，智能体退回用这里按“故障类型 + 表现”写的通用方案，给出 TOP3 推荐。"],
        ["范围", f"先做工单最多的三类：设备离线、电源故障、外观异常。机电工单（排除机器人巡检、系统导入）共 {n_all} 张，这三类 {n3} 张，占 {n3 / n_all:.1%}。"],
        ["依据", "方案内容只依据规范和隧道手册（见“依据摘录”表），不用工单内容，避免拿工单写答案再拿工单测试。工单只用来统计哪些表现最常见。"],
        ["来源", "；".join(src_name.values())],
        ["注意", "“北京招标文件”在项目文件夹里的文件名是“北京市机电设施养护技术规范.pdf”，实际是北京市公路事业发展中心 2024 年发布的六环路运营养护项目招标文件，养护要求在第七章“技术规范”。它是政府单位公开文件，但不是正式发布的标准，引用时请写实际名称。"],
        ["注意", "JTG 5130 的条文来自 OCR 识别文本整理，个别字可能有误，正式引用前请对照原件。"],
        ["依据充分度", "充分：规范里有对应的排查或维修流程；一般：有相关要求但不完整；较少：主要是通用经验，审核时请重点看。"],
        ["设备离线怎么推荐", "设备离线工单的描述 98% 都是同一句“中控平台在数据采集周期内无法接收到通信信号”，没有更细的表现，所以按设备的接入方式（PLC、网络、火灾报警回路、电力监控）决定三个可能原因的先后，见“TOP3推荐组合”和“离线设备接入方式”。接入方式是按设备类型推断的，需要和各隧道实际接线核对。"],
        ["电源故障、外观异常怎么推荐", "用“表现关键词”在工单缺陷描述里匹配主方案，再配两个最相关的方案；匹配不上的用默认组合。匹配情况见“工单匹配统计”。"],
        ["智能体调用顺序（建议）", "1）先查主表里该设备 + 该故障类型的专用方案；2）没有或不足三条时，用本表的通用方案补足 TOP3；3）同一时段、同一区域多台设备同时离线时，把 TY-LX-01 放第一位。"],
        ["覆盖率口径（待老师确认）", "通用方案算不算“覆盖”需要老师确认。建议汇报时分开写“专用方案覆盖率”和“含通用方案覆盖率”。"],
        ["维修策略（RCM）", "全部写“待定/需RCM分析”：同一条通用方案适用于重要度不同的设备，策略应结合设备重要度 A/B/C 判定。"],
        ["共同注意事项", cfg["common_note"]],
    ]
    ws = wb.create_sheet("说明")
    for r in lines:
        ws.append(r)
    ws["A1"].font = Font(bold=True, size=13)
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 120
    for row in ws.iter_rows(min_row=3):
        row[0].font = Font(bold=True)
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")

    # 2. 通用方案（字段与主表一致，另加几列）
    rows = []
    for p in cfg["plans"]:
        refs = "；".join(f"{short_name(src_name[d['来源']])} {d['位置']}" for d in p["依据"])
        small = "按接入方式" if p["缺陷类型"] == "设备离线" else "按故障表现"
        rows.append([p["id"], "通用", small, p["缺陷类型"], p["故障名称"], p["故障现象"], numbered(p["故障原因"]),
                     numbered(p["诊断步骤"]), numbered(p["维修措施"]), p["维修策略"], p["维修成果"], refs,
                     p.get("适用条件") or "", "待审核", p["缺陷类型"], p.get("表现关键词") or "（按接入方式排序，不按描述匹配）",
                     p["依据充分度"], plan_hits.get(p["id"], 0) if p.get("表现关键词") else ""])
    ws = sheet(wb, "通用方案",
               ["编号", "大类", "小类", "故障类型", "故障名称", "故障现象", "故障原因", "诊断步骤", "维修措施", "维修策略（RCM）",
                "维修成果", "参考来源", "适用条件/备注", "人工审核", "平台缺陷类型", "表现关键词", "依据充分度", "匹配为主方案的工单数"],
               rows, [11, 6, 10, 10, 24, 30, 36, 48, 48, 14, 28, 40, 30, 8, 10, 22, 9, 10])
    for row in ws.iter_rows(min_row=2):
        color = LEVEL_FILL.get(row[16].value)
        if color:
            row[16].fill = PatternFill("solid", fgColor=color)

    # 3. TOP3 推荐组合
    name = {pid: f"{pid} {p['故障名称']}" for pid, p in plans.items()}
    rows = []
    for typ in ("设备离线", "电源故障", "外观异常"):
        total = len(by_type[typ])
        for cond, ids in top3[typ].items():
            n = cond_count.get((typ, cond), 0)
            label = cond if typ == "设备离线" else ("匹配不上任何表现" if cond == "未匹配" else f"匹配到 {name[cond]}")
            rows.append([typ, label, *[name[i] for i in ids], n, f"{n / total:.1%}" if total else ""])
    sheet(wb, "TOP3推荐组合", ["缺陷类型", "条件", "推荐 1", "推荐 2", "推荐 3", "工单数", "占该类型"],
          rows, [10, 30, 36, 36, 36, 8, 9])

    # 4. 离线设备接入方式
    rows = []
    for dev, n in dev_offline.most_common():
        g = dev_access.get(dev, "未分类")
        rows.append([dev, g, n, " → ".join(top3["设备离线"][g]),
                     access.get(g, {}).get("依据", "资料中未找到接入方式，按默认顺序；请按实际接线核对")])
    sheet(wb, "离线设备接入方式", ["设备类型", "接入方式（推断）", "离线工单数", "TOP3 顺序", "依据"], rows, [20, 14, 10, 34, 90])

    # 5. 依据摘录
    rows = [[p["id"], p["故障名称"], src_name[d["来源"]], d["位置"], d["摘录"], p["依据充分度"]]
            for p in cfg["plans"] for d in p["依据"]]
    sheet(wb, "依据摘录", ["方案编号", "方案名称", "来源", "位置", "原文摘录（整理）", "依据充分度"], rows, [11, 26, 40, 30, 80, 9])

    # 6. 工单匹配统计
    rows = []
    for typ in ("电源故障", "外观异常"):
        total = len(by_type[typ])
        hit = total - cond_count.get((typ, "未匹配"), 0)
        rows.append([typ, total, hit, f"{hit / total:.1%}", "；".join(f"{d or '（空）'}×{n}" for d, n in unmatched[typ].most_common(25))])
    total = len(by_type["设备离线"])
    known = total - cond_count.get(("设备离线", "未分类"), 0)
    rows.append(["设备离线", total, known, f"{known / total:.1%}",
                 "设备离线按接入方式推荐，这里的“匹配”指设备类型已归入某种接入方式；未分类的按默认顺序推荐"])
    sheet(wb, "工单匹配统计", ["缺陷类型", "工单数", "匹配到具体方案", "匹配率", "没匹配上的描述（去掉编号后，前 25 种）"],
          rows, [10, 8, 12, 8, 140])

    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print(f"已生成：{OUT}")
    print(f"机电工单 {n_all} 张；三类合计 {n3} 张（{n3 / n_all:.1%}）")
    for typ in ("设备离线", "电源故障", "外观异常"):
        print(f"  {typ}: " + "，".join(f"{c} {n}" for (t, c), n in sorted(cond_count.items()) if t == typ))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
