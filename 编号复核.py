"""在仓库根目录用 Python 运行本脚本（依赖 openpyxl 3.1.5），生成独立的复核工作簿。"""

import re
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


SOURCE = Path(__file__).with_name("修改(1).xlsx")
OUTPUT = SOURCE.with_name("机电知识库编号复核与修正建议.xlsx")
NAVY, TEAL, PALE, GREEN = "173451", "006B68", "EDF3F9", "DBF3EB"
FIELDS = (
    "编号", "大类编码", "大类", "小类编码", "小类", "合并编码", "故障类型", "故障名称",
    "故障现象", "故障原因", "诊断步骤", "维修措施", "维修策略（RCM）", "维修成果",
    "参考来源", "适用条件/备注", "人工审核",
)
MANUAL = "手册故障模式"
OTHER = "其它缺陷类型"
# 仅按设备编码和原名精确匹配。类型用于初筛，不作为业务平台的正式字典。
PROPOSALS = {
    ("EPSPSB", "不起动或起动后立即停止"): ("启停异常", "排水泵无法启动或启动后立即停机"),
    ("EPSPSB", "不出水或出水量不足"): ("流量异常", "排水泵不出水或出水量不足"),
    ("EPSPSB", "泵出水过少或不出水"): ("流量异常", "排水泵不出水或出水量不足"),
    ("EPSPSB", "过电流"): ("电流异常", "排水泵过电流"),
    ("EPSPSB", "振动或噪音过大"): ("振动/噪声异常", "排水泵振动或噪声过大"),
    ("EPSPSB", "热动型保护器动作"): ("保护动作", "排水泵热动型保护器动作"),
    ("EPSPSB", "泵运行，但电机保护跳闸"): ("保护动作", "排水泵运行时电机保护跳闸"),
    ("EPSPSB", "泵不起动"): ("启停异常", "排水泵无法启动"),
    ("EPSPSB", "稍运转即停止"): ("启停异常", "排水泵短时运行后停机"),
    ("EPSPSB", "液位传感器使用时，泵不会停止工作"): ("启停异常", "使用液位传感器时排水泵不停机"),
    ("EPSPSB", "泵连续快速地启动、停止、启动"): ("启停异常", "排水泵频繁启停"),
    ("EXFYLB", "压力表压力不显示"): ("显示异常", "压力表无压力显示"),
    ("EXFYLF", "阀组连接处有渗漏"): ("渗漏", "雨淋阀组连接处渗漏"),
    ("EXFYLF", "雨淋阀不动作"): ("动作异常", "雨淋阀不动作"),
    ("EXFYLF", "雨淋阀不复位"): ("动作异常", "雨淋阀不复位"),
    ("EXFYLF", "雨淋阀关闭不严"): ("密封异常", "雨淋阀关闭不严"),
    ("ETFZFJ", "电机轴承温升过高"): ("温升异常", "轴流风机电机轴承温升过高"),
    ("ETFZFJ", "风机振动过大"): ("振动/噪声异常", "轴流风机振动过大"),
    ("ETFZFJ", "风机调试及运行时电流过大"): ("电流异常", "轴流风机调试及运行时电流过大"),
}


def plan(rows):
    highest = defaultdict(int)
    for i, (code, major, _, minor, _, prefix, *rest) in enumerate(rows, 2):
        valid_parts = all(isinstance(part, str) and re.fullmatch("[A-Z]{3}", part)
                          for part in (major, minor))
        valid_code = isinstance(code, str) and re.fullmatch("[A-Z]{6}-[0-9]{3}", code)
        if not valid_parts or not valid_code or prefix != major + minor or code[:6] != prefix:
            raise ValueError(f"原表第 {i} 行编号或合并编码异常，请先核对设备字典")
        highest[prefix] = max(highest[prefix], int(code[-3:]))

    first, changes = {}, []
    for i, row in enumerate(rows, 2):
        code, prefix = row[0], row[5]
        if code not in first:
            first[code] = i
            continue
        # 先统计整表最大号，避免占用排在冲突行之后的已有编号。
        highest[prefix] += 1
        if highest[prefix] > 999:
            raise ValueError(f"{prefix} 三位流水号已用尽，需人工确认扩码规则")
        changes.append((first[code], i, f"{prefix}-{highest[prefix]:03d}"))
    return changes


def paint(cells, background, color=NAVY, bold=False, size=11):
    for cell in cells:
        cell.fill = PatternFill("solid", fgColor=background)
        cell.font = Font(name="微软雅黑", size=size, bold=bold, color=color)
        cell.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)


def layout(sheet, widths):
    for i, width in enumerate(widths, 1):
        sheet.column_dimensions[get_column_letter(i)].width = width
    sheet.sheet_view.showGridLines = False
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 1


def overview(sheet, rows, revised, changes):
    layout(sheet, [23, 23, 23, 23, 23])

    def band(text, background=PALE, color=NAVY, height=30, size=11):
        sheet.append([text])
        n = sheet.max_row
        sheet.merge_cells(start_row=n, start_column=1, end_row=n, end_column=5)
        sheet.row_dimensions[n].height = height
        paint(sheet[n], background, color, True, size)

    def line(values, header=False):
        sheet.append(values)
        n = sheet.max_row
        sheet.row_dimensions[n].height = 25
        if header:
            paint(sheet[n], TEAL, "FFFFFF", True)
        else:
            paint(sheet[n], PALE if n % 2 else "FFFFFF")
            paint(sheet[n][-1:], GREEN, TEAL, True)

    band("机电故障知识库  |  编号冲突复核", NAVY, "FFFFFF", 43, 18)
    band(f"来源：{SOURCE.name}   ·   仅修正副本编号，保留全部条目   ·   供小组审核，未替换原库")
    line(["版本", "知识条目", "不同编号数", "冲突涉及条目", "重复编号组数"], True)
    for label, records in [("原表", rows), ("建议版", revised)]:
        counts = Counter(r[0] for r in records)
        conflicts = [n for n in counts.values() if n > 1]
        line([label, len(records), len(counts), sum(conflicts), len(conflicts)])
    band(f"共建议改号 {len(changes)} 条   |   每个重复编号按原表顺序保留首条，其余从该前缀原最大号之后续编。", GREEN, TEAL)
    line(["设备编码", "涉及设备", "重复编号组数", "原最大号", "建议新增流水号"], True)
    groups = defaultdict(list)
    for _, i, new in changes:
        groups[new[:6]].append((rows[i - 2], int(new[-3:])))
    for prefix, items in sorted(groups.items()):
        start, end = items[0][1], items[-1][1]
        line([prefix, "、".join(sorted({r[4] for r, _ in items})), len({r[0] for r, _ in items}),
              f"{start - 1:03d}", f"{start:03d}" if start == end else f"{start:03d} – {end:03d}"])
    if changes:
        a, b, new = changes[0]
        left, right = rows[a - 2], rows[b - 2]
        band(f"实例  |  {left[0]} 同时指向第 {a} 行「{left[7]}」和第 {b} 行「{right[7]}」。\n"
             f"保留第 {a} 行编号，第 {b} 行建议改为 {new}。两条知识均保留。", PALE, NAVY, 55)
    band("复核方法  |  打开「改号对照」查看每一组的原表行号和故障名称；「建议版」中绿色编号为改动项。")
    band("入库质量  |  查看「子系统缺口」「手册分类建议」「逐条复核」；候选分类未写回建议版。", GREEN, TEAL)
    band("使用边界  |  先出现不代表更权威。正式入库前须核对外部引用，不能只按旧编号批量替换。\n"
         "本次只检查编号格式、前缀一致性和唯一性，不代表业务字典覆盖率或推荐命中率。", NAVY, "FFFFFF", 48)


def table(book, title, headings, widths, values):
    sheet = book.create_sheet(title)
    layout(sheet, widths)
    sheet.page_setup.fitToHeight = 0
    sheet.print_title_rows = "1:1"
    sheet.freeze_panes = "C2"
    sheet.append(headings)
    sheet.row_dimensions[1].height = 36
    paint(sheet[1], NAVY, "FFFFFF", True)
    for i, row in enumerate(values, 2):
        sheet.append(row)
        sheet.row_dimensions[i].height = 38
        paint(sheet[i], PALE if i % 2 else "FFFFFF", size=10)
    sheet.auto_filter.ref = sheet.dimensions


def audit(book, rows):
    systems = defaultdict(Counter)
    names = Counter()
    details = []
    for i, r in enumerate(rows, 2):
        code, _, system, _, device, prefix, kind, name = r[:8]
        proposal = ("", "")
        if kind == MANUAL:
            names[prefix, name] += 1
            proposal = PROPOSALS.get((prefix, name), ("待人工分类", ""))
        elif kind == OTHER:
            proposal = ("待核对业务字典", "")

        missing = [k for k, v in zip(FIELDS[8:15], r[8:15]) if not (v or "").strip()]
        measures = "维修措施" not in missing
        strategy = "维修策略（RCM）" not in missing
        source = (r[14] or "").startswith("数据库/隧道/缺陷清单.xlsx")
        status = {
            (False, False): "两项均缺", (True, False): "仅有措施",
            (False, True): "仅有策略", (True, True): "两项均填",
        }[measures, strategy]
        systems[system].update(["条目数", status])
        if kind in (MANUAL, OTHER):
            systems[system][kind] += 1
        if source and not (measures or strategy):
            systems[system]["双缺且来自缺陷清单"] += 1
        details.append([i, code, system, device, kind, name, *proposal, status,
                        "、".join(missing) or "无", "是" if source else "否", r[16] or "未填"])

    columns = ["条目数", "两项均缺", "双缺且来自缺陷清单", "仅有措施", "仅有策略", "两项均填", MANUAL, OTHER]
    totals = sum(systems.values(), Counter())
    ordered = sorted(systems.items(), key=lambda item: -item[1]["两项均缺"])
    table(book, "子系统缺口", ["子系统（措施与策略）", *columns], [26, 12, 14, 19, 14, 14, 14, 16, 16],
          [[system, *(counts[k] for k in columns)] for system, counts in [("全库合计", totals), *ordered]])
    table(book, "手册分类建议", ["设备编码", "原故障名称", "条数", "候选类型", "候选名称", "业务审核"],
          [15, 36, 10, 20, 40, 16],
          [[prefix, name, count, *PROPOSALS.get((prefix, name), ("待人工分类", "")), "待确认"]
           for (prefix, name), count in names.most_common()])
    table(book, "逐条复核", ["原表行", "建议版编号", "子系统", "设备小类", "原类型", "原故障名称",
                         "候选类型", "候选名称", "措施与策略", "现象至来源的缺失字段", "引用缺陷清单", "原人工审核"],
          [11, 19, 25, 23, 21, 42, 21, 38, 14, 46, 15, 14], details)


def main():
    book = load_workbook(SOURCE)
    data = book["Sheet1"]
    if tuple(c.value for c in data[1]) != FIELDS:
        raise ValueError("原表字段顺序已变化，请核对表头")
    rows = list(data.values)[1:]
    changes = plan(rows)
    data.title = "建议版"
    data.sheet_view.tabSelected = False
    data.freeze_panes = "B2"
    data.auto_filter.ref = data.dimensions
    widths = [20, 13, 26, 13, 26, 14, 22, 44, 60, 52, 52, 52, 42, 42, 54, 46, 14]
    for i, width in enumerate(widths, 1):
        data.column_dimensions[get_column_letter(i)].width = width
    data.row_dimensions[1].height = 30
    paint(data[1], NAVY, "FFFFFF", True)
    detail = book.create_sheet("改号对照", 0)
    layout(detail, [18, 19, 10, 34, 10, 34, 18])
    detail.append(["原编号", "设备小类", "保留行", "保留行故障名称", "改号行", "改号行故障名称", "建议新编号"])
    detail.row_dimensions[1].height = 32
    paint(detail[1], NAVY, "FFFFFF", True)
    for a, b, new in sorted(changes, key=lambda item: rows[item[1] - 2][0]):
        left, right = rows[a - 2], rows[b - 2]
        detail.append([right[0], right[4], a, left[7], b, right[7], new])
        n = detail.max_row
        detail.row_dimensions[n].height = 40
        paint(detail[n], PALE if n % 2 else "FFFFFF")
        paint(detail[n][-1:], GREEN, TEAL, True)
        data.cell(b, 1).value = new
        paint([data.cell(b, 1)], GREEN, TEAL, True)
    detail.auto_filter.ref = detail.dimensions
    detail.freeze_panes = "C2"
    revised = list(data.values)[1:]
    if plan(revised):
        raise ValueError("建议版仍存在编号冲突，停止导出")
    summary = book.create_sheet("汇报首页", 0)
    overview(summary, rows, revised, changes)
    audit(book, revised)
    book.active = summary
    book.save(OUTPUT)


if __name__ == "__main__":
    main()
