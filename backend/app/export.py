from io import BytesIO
from openpyxl import Workbook

def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value

def export_results(items):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Results"
    sheet.sheet_view.rightToLeft = True
    sheet.append(["ID", "Type", "Summary", "Source", "Evidence", "Status", "Note"])
    for item in items:
        sheet.append([safe_cell(v) for v in (item.id, item.kind, item.summary, item.source_url, item.evidence, item.review_status, item.note)])
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    output = BytesIO()
    workbook.save(output)
    return output.getvalue()
