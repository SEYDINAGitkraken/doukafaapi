import json

from src.api import errors


def test_error_response_without_message(app_context):
    response = errors.error_response(404)
    assert response.status_code == 404
    payload = json.loads(response.get_data(as_text=True))
    assert payload == {"error": "Not Found"}


def test_error_response_with_message(app_context):
    response = errors.error_response(500, "boom")
    assert response.status_code == 500
    payload = json.loads(response.get_data(as_text=True))
    assert payload["error"] == "Internal Server Error"
    assert payload["message"] == "boom"


def test_error_response_unknown_status(app_context):
    response = errors.error_response(799)
    assert response.status_code == 799
    payload = json.loads(response.get_data(as_text=True))
    assert payload["error"] == "Unknown error"


def test_bad_request(app_context):
    response = errors.bad_request("missing field")
    assert response.status_code == 400
    payload = json.loads(response.get_data(as_text=True))
    assert payload["error"] == "Bad Request"
    assert payload["message"] == "missing field"
