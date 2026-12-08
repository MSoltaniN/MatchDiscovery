from backend.app.independent_search import search_queries

def test_search_dedup():
    class Fake:
        def __init__(self, **kwargs): pass
        def text(self, *args, **kwargs):
            return [{"href":"https://example.org","title":"Forum"},{"href":"javascript:bad","title":"Bad"}]
    assert search_queries(["one","two"], Fake) == {"https://example.org":"Forum"}
