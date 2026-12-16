"""离线留一评测。输入：建议版工作簿、现场处置样本.csv；输出：Top3试测.xlsx。"""

import csv
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment

from 编号复核 import FIELDS, GREEN, NAVY, PALE, layout, paint


ROOT = Path(__file__).parent
FIELD = ROOT / "现场处置样本.csv"
SOURCE = ROOT / "机电知识库编号复核与修正建议.xlsx"
OUTPUT = ROOT / "Top3试测.xlsx"


def extract(path):
    """从组员的扩展表提取现场记录，不把“同类工单参考”当成实际处置。"""
    rows = load_workbook(path, read_only=True)["Sheet1"].values
    if next(rows)[:len(FIELDS)] != FIELDS:
        raise ValueError("扩展表字段顺序不符")
    records = []
    for i, row in enumerate(rows, 2):
        action = row[11] or ""
        if not action.startswith("现场处置："):
            continue
        ids = re.findall(r"缺陷ID\s*(\d+)", row[14])
        if not ids or len(ids) != row[14].count("缺陷ID"):
            raise ValueError(f"第 {i} 行缺陷 ID 无法完整解析")
        records.append([i, row[0], row[2], row[4], row[8], action[5:], ";".join(ids)])
    if not records:
        raise ValueError("未找到现场处置记录")
    with FIELD.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["原表行", "编号", "子系统", "设备小类", "故障现象", "现场处置", "缺陷ID"])
        writer.writerows(records)


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text).lower() if c.isalnum())


def primary(text):
    strategy = text.split("策略：")[-1]
    for label, prefixes in {
        "视情维修": ("视情维修", "状态检修"),
        "事后维修": ("事后维修",),
        "隐患检测": ("隐患检测", "故障查找"),
        "定期维护": ("定期维护", "定期保养", "定期检测", "系统运行1个月自动月检", "经常性检修1次/季"),
        "定期更换": ("定期更换",),
        "紧急抢修": ("紧急抢修",),
        "改善性维修": ("改善性维修", "改进设计"),
    }.items():
        if strategy.startswith(prefixes):
            return label
    raise ValueError(f"未定义首项策略归类：{text}")


@dataclass(frozen=True)
class Case:
    row: int
    code: str
    system: str
    device: str
    symptom: str
    answer: str
    ids: frozenset = frozenset()


def samples():
    rows = load_workbook(SOURCE, read_only=True)["建议版"].values
    if next(rows) != FIELDS:
        raise ValueError("建议版字段顺序不符")
    rcm = [Case(i, r[0], r[2], r[4], r[8], primary(r[12]))
           for i, r in enumerate(rows, 2) if r[12] and not r[12].startswith("待定")]
    with FIELD.open(encoding="utf-8-sig") as file:
        field = [Case(int(r["原表行"]), r["编号"], r["子系统"], r["设备小类"],
                      r["故障现象"], r["现场处置"], frozenset(r["缺陷ID"].split(";")))
                 for r in csv.DictReader(file)]
    if any(not c.ids or "" in c.ids for c in field):
        raise ValueError("现场样本缺少缺陷 ID")
    return rcm, field


def evaluate(cases, *, device_only, remove_copies=True):
    if not cases or len({c.code for c in cases}) != len(cases):
        raise ValueError("样本为空或存在重复编号")
    texts = {c.code: normalize(c.symptom) for c in cases}
    if any(not texts[c.code] or not normalize(c.answer) for c in cases):
        raise ValueError("存在空现象或空答案")
    grams = {code: set(zip(t, t[1:])) for code, t in texts.items()}
    for q in cases:
        pool = [c for c in cases if c.code != q.code and c.system == q.system
                and (not device_only or (c.code[:6], c.device) == (q.code[:6], q.device))
                and not q.ids.intersection(c.ids)
                and (not remove_copies or texts[c.code] != texts[q.code])]
        scores = []
        for c in pool:
            a, b = grams[q.code], grams[c.code]
            if a & b:
                scores.append((len(a & b) / len(a | b), c))
        # 先按现象相似度排序，再保留每个不同方案的最高分实例。
        options = {}
        for score, c in sorted(scores, key=lambda pair: (-pair[0], pair[1].code)):
            options.setdefault(normalize(c.answer), (score, c))
        target = normalize(q.answer)
        top = list(options)[:3]
        rank = top.index(target) + 1 if target in top else 0
        frequency = Counter(normalize(c.answer) for c in pool)
        common = sorted(frequency, key=lambda key: (-frequency[key], key))[:3]
        if rank:
            reason = "命中"
        elif not pool:
            reason = "留出后无候选"
        elif target not in frequency:
            reason = "候选无同标签"
        elif target not in options:
            reason = "同标签无共同二元组"
        else:
            reason = "同标签排在前三之外"
        recommendations = []
        for key in top:
            score, c = options[key]
            recommendations.append(f"{c.answer}\n{c.code} · {score:.3f}")
        yield [q.row, q.code, q.system, q.device, q.symptom, q.answer, len(pool),
               *recommendations, *[None] * (3 - len(top)), rank or None, reason,
               "是" if target in common else "否"]


def sheet(book, name, headers, widths, rows):
    ws = book.create_sheet(name)
    layout(ws, widths)
    ws.page_setup.fitToHeight = 0
    ws.print_title_rows = "1:1"
    ws.freeze_panes = "C2"
    ws.append(headers)
    paint(ws[1], NAVY, "FFFFFF", True)
    ws.row_dimensions[1].height = 36
    for i, row in enumerate(rows, 2):
        ws.append(row)
        ws.row_dimensions[i].height = 96 if len(row) == 13 else 40
        paint(ws[i], PALE if i % 2 else "FFFFFF", size=10)
    ws.auto_filter.ref = ws.dimensions
    return ws


def main():
    rcm, field = samples()
    book = Workbook()
    book.remove(book.active)
    summary, systems = [], []
    for name, cases, device_only, strict in [
        ("RCM首项分类", rcm, False, True),
        ("现场处置严格", field, True, True),
        ("现场处置保留同文", field, True, False),
    ]:
        rows = list(evaluate(cases, device_only=device_only, remove_copies=strict))
        detail = sheet(book, name,
                       ["来源行", "查询编号", "子系统", "设备小类", "查询现象", "留出答案",
                        "候选条数", "Top1", "Top2", "Top3", "命中位次", "判定", "频次基线命中"],
                       [10, 18, 24, 20, 52, 28, 10, 30, 30, 30, 10, 21, 12], rows)
        for i, row in enumerate(rows, 2):
            if row[10]:
                paint([detail.cell(i, 7 + row[10])], GREEN, size=10)
        for system in ["全库", *sorted({c.system for c in cases})]:
            selected = [r for r in rows if system == "全库" or r[2] == system]
            counts = Counter(r[11] for r in selected)
            total, hits = len(selected), counts["命中"]
            values = [name, system, total, sum(r[10] == 1 for r in selected), hits,
                      hits / total, sum(r[12] == "是" for r in selected) / total,
                      counts["留出后无候选"], counts["候选无同标签"],
                      counts["同标签无共同二元组"], counts["同标签排在前三之外"]]
            (summary if system == "全库" else systems).append(values)
        print(f"{name}: Top3 {summary[-1][4]}/{len(rows)}，{summary[-1][5]:.1%}")
    overview = sheet(book, "离线试测",
                     ["任务", "范围", "样本", "Top1命中", "Top3命中", "Top3率", "仅按频次Top3率",
                      "无候选", "无同标签", "无共同二元组", "排在前三外"],
                     [23, 26, 10, 12, 12, 12, 15, 11, 12, 14, 12], summary + systems)
    for i in range(2, overview.max_row + 1):
        if i <= 4:
            paint(overview[i], GREEN, bold=True)
        for cell in overview[i][5:7]:
            cell.number_format = "0.0%"
    for note in [
        "库内留一试测，不是业务验收。RCM 在同子系统预测首项策略类别，不能跨设备套用维修措施。",
        "现场处置按同设备、排除同缺陷 ID，比较整条处置文字。严格组再去掉相同现象，保留同文组仅作重复影响对照。",
        "每次留出查询本身。前三个不同答案按现象字符二元组 Jaccard 排序；零分不返回。频次基线不读现象。",
        "来源行：RCM 对应建议版，现场对应组员扩展表。明细中绿色为匹配项，数字为相似度而非置信度；空位不补齐。",
    ]:
        i = overview.max_row + 1
        overview.merge_cells(start_row=i, start_column=1, end_row=i, end_column=11)
        overview.cell(i, 1, note).alignment = Alignment(vertical="center", wrap_text=True)
        overview.row_dimensions[i].height = 30
    book.move_sheet(overview, offset=-3)
    book.active = overview
    book.save(OUTPUT)


if __name__ == "__main__":
    main()
