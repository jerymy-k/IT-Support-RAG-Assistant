from unittest.mock import Mock

import pytest

from app.core.exceptions import AppException
from app.services.history_service import (
    get_history,
    get_query_by_id
)


def test_get_history():
    db = Mock()

    db.scalar.return_value = 1
    db.scalars.return_value.all.return_value = [
        Mock(id=1, userid=1)
    ]

    result = get_history(
        db,
        user_id=1,
        page=1,
        page_size=10
    )

    assert result["total"] == 1
    assert result["page"] == 1
    assert result["page_size"] == 10
    assert len(result["items"]) == 1


def test_get_empty_history():
    db = Mock()

    db.scalar.return_value = 0
    db.scalars.return_value.all.return_value = []

    result = get_history(db, user_id=1, page=1, page_size=10)

    assert result["total"] == 0
    assert result["items"] == []


def test_get_query_by_id():
    db = Mock()

    query = Mock(id=1, userid=1)
    db.scalar.return_value = query

    assert get_query_by_id(db, 1, 1) is query


def test_query_not_found():
    db = Mock()
    db.scalar.return_value = None

    with pytest.raises(AppException) as exc:
        get_query_by_id(db, 1, 999)

    assert exc.value.status_code == 404