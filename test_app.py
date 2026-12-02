from app import app


def test_status_code():
    client = app.test_client()
    response = client.get("/")

    assert response.status_code == 200


def test_response_body():
    client = app.test_client()
    response = client.get("/")

    assert response.get_json() == {"status": "success"}


def test_invalid_route():
    client = app.test_client()
    response = client.get("/invalid")

    assert response.status_code == 404