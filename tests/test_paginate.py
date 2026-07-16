from src.flaskModels.paginate import PaginatedAPIMixin


class _Item:
    def __init__(self, value):
        self.value = value

    def to_dict(self):
        return {"value": self.value}


class _FakePagination:
    def __init__(self, items, pages, total, has_next, has_prev):
        self.items = items
        self.pages = pages
        self.total = total
        self.has_next = has_next
        self.has_prev = has_prev


class _FakeQuery:
    def __init__(self, pagination):
        self._pagination = pagination
        self.paginate_kwargs = None

    def paginate(self, **kwargs):
        self.paginate_kwargs = kwargs
        return self._pagination


def test_to_collection_dict_middle_page(request_context):
    pagination = _FakePagination(
        items=[_Item(1), _Item(2)], pages=3, total=6, has_next=True, has_prev=True
    )
    query = _FakeQuery(pagination)

    data = PaginatedAPIMixin.to_collection_dict(
        query, page=2, per_page=2, endpoint="api.get_users"
    )

    assert data["items"] == [{"value": 1}, {"value": 2}]
    assert data["_meta"] == {
        "page": 2,
        "per_page": 2,
        "total_pages": 3,
        "total_items": 6,
    }
    assert data["_links"]["self"].endswith("page=2&per_page=2")
    assert "page=3" in data["_links"]["next"]
    assert "page=1" in data["_links"]["prev"]
    # error_out=False must be forwarded so out-of-range pages don't 404.
    assert query.paginate_kwargs["error_out"] is False


def test_to_collection_dict_first_page_has_no_prev(request_context):
    pagination = _FakePagination(
        items=[], pages=1, total=0, has_next=False, has_prev=False
    )
    query = _FakeQuery(pagination)

    data = PaginatedAPIMixin.to_collection_dict(
        query, page=1, per_page=10, endpoint="api.get_users"
    )

    assert data["items"] == []
    assert data["_links"]["next"] is None
    assert data["_links"]["prev"] is None
