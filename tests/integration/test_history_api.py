def test_history_pagination(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.query_service.generate_answer",
        lambda question: {
            "answer": "Test answer",
            "sources": []
        }
    )

    ids = []

    for i in range(3):
        response = client.post(
            "/query",
            json={"question": f"Question {i}"},
            headers=auth_headers
        )

        ids.append(response.json()["id"])

    response = client.get(
        "/history?page=1&page_size=2",
        headers=auth_headers
    )

    result = response.json()

    assert response.status_code == 200
    assert result["total"] == 3
    assert len(result["items"]) == 2
    assert result["items"][0]["id"] == ids[2]

    response = client.get(
        "/history?page=2&page_size=2",
        headers=auth_headers
    )

    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["id"] == ids[0]


def test_history_isolation(client, auth_headers, monkeypatch):
    monkeypatch.setattr(
        "app.services.query_service.generate_answer",
        lambda question: {
            "answer": "Private answer",
            "sources": []
        }
    )

    query = client.post(
        "/query",
        json={"question": "Private question"},
        headers=auth_headers
    ).json()

    second_user = {
        "email": "second@example.com",
        "password": "TestPassword456!"
    }

    client.post("/auth/register", json=second_user)

    token = client.post(
        "/auth/login", json=second_user
    ).json()["access_token"]

    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/history", headers=headers)

    assert response.json()["total"] == 0
    assert response.json()["items"] == []

    response = client.get(
        f"/history/{query['id']}",
        headers=headers
    )

    assert response.status_code == 404

    response = client.get(
        f"/history/{query['id']}",
        headers=auth_headers
    )

    assert response.status_code == 200


def test_history_requires_authentication(client):
    assert client.get("/history").status_code == 401
    assert client.get("/history/1").status_code == 401