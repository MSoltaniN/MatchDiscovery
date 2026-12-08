import asyncio
from backend.app.analysis import analyze_community

class FakeGateway:
    async def complete(self, messages, max_tokens):
        return '{"description":"عنوان انجمن","relevance_reason":"اطلاعات محدود است"}'

def test_structured_analysis():
    result = asyncio.run(analyze_community(FakeGateway(), "انجمن", "مطالعه"))
    assert result.description == "عنوان انجمن"
