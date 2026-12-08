from io import BytesIO
from types import SimpleNamespace
from openpyxl import load_workbook
from backend.app.export import export_results

def test_export():
    item = SimpleNamespace(id=1, kind="community", summary="=1+1", source_url="https://example.org", evidence="عنوان", review_status="new", note="")
    sheet = load_workbook(BytesIO(export_results([item]))).active
    assert sheet["C2"].value == "'=1+1"
    assert sheet["E2"].value == "عنوان"
