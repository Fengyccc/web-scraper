import csv
import os
from datetime import datetime
from typing import Optional


def export_csv(data: list[dict], filepath: str, fields: Optional[list[str]] = None):
    """将数据导出为 CSV 文件（UTF-8 with BOM，Excel 可直接打开不乱码）。

    Args:
        data: 数据列表，每项是一个字典
        filepath: 输出文件路径
        fields: 指定列名及顺序，不传则自动从第一条数据提取
    """
    if not data:
        print("无数据可导出")
        return

    if fields is None:
        fields = list(data[0].keys())

    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(data)

    print(f"CSV 已导出: {filepath} ({len(data)} 条)")


def export_excel(data: list[dict], filepath: str, fields: Optional[list[str]] = None):
    """将数据导出为 Excel 文件。

    Args:
        data: 数据列表
        filepath: 输出 .xlsx 文件路径
        fields: 指定列名及顺序
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment

    if not data:
        print("无数据可导出")
        return

    if fields is None:
        fields = list(data[0].keys())

    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)

    wb = Workbook()
    ws = wb.active
    ws.title = "数据"

    # 写表头（加粗 + 灰底）
    header_font = Font(bold=True, size=11)
    header_fill = PatternFill(start_color="E0E0E0", end_color="E0E0E0", fill_type="solid")
    for col_idx, field in enumerate(fields, start=1):
        cell = ws.cell(row=1, column=col_idx, value=field)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    # 写数据
    for row_idx, item in enumerate(data, start=2):
        for col_idx, field in enumerate(fields, start=1):
            ws.cell(row=row_idx, column=col_idx, value=item.get(field, ""))

    # 自动调整列宽
    for col_idx, field in enumerate(fields, start=1):
        max_len = max(
            len(str(field)),
            max((len(str(item.get(field, ""))) for item in data), default=0),
        )
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = min(
            max_len + 4, 60
        )

    # 冻结首行
    ws.freeze_panes = "A2"

    wb.save(filepath)
    print(f"Excel 已导出: {filepath} ({len(data)} 条)")
