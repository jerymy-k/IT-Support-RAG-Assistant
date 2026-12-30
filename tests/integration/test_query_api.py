from sqlalchemy.orm import Session

from app.models.query import Query


def test_query_requires_authentication(client):
    response = client.post("/query", json={
        "question": "How to fix Wi-Fi?"
    })

    assert response.status_code == 401


def test_empty_question(client, auth_headers):
    response = client.post(
        "/query",
        json={"question": "   "},
        headers=auth_headers
    )

    assert response.status_code == 422


def test_query_persistence(
    client, auth_headers, test_engine, monkeypatch
):
    monkeypatch.setattr(
        "app.services.query_service.generate_answer",
        lambda question: {
            "answer": "Check the Wi-Fi driver.",
            "sources": [{
                "source": "test.pdf",
                "page": 51,
                "chunk_id": "51_1"
            }]
        }
    )

    response = client.post(
        "/query",
        json={"question": "How to fix Wi-Fi?"},
        headers=auth_headers
    )

    assert response.status_code == 200

    result = response.json()

    assert result["answer"] == "Check the Wi-Fi driver."
    assert result["sources"][0]["page"] == 51

    with Session(test_engine) as db:
        query = db.get(Query, result["id"])

        assert query is not None
        assert query.userid == 1
        assert query.question == "How to fix Wi-Fi?"
        assert query.answer == result["answer"]