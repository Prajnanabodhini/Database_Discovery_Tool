"""Synthetic sign-in helpers for dashboard regression tests."""

from mssql_database_documenter.web.app import create_app


TEST_OPERATOR_CODE = "synthetic-operator-code-for-offline-tests"


def make_operator_app(*, settings, testing=True):
    return create_app(settings=settings, testing=testing, operator_code=TEST_OPERATOR_CODE)


def origin(client):
    return f"http://{client.application.config['SERVER_NAME']}"


def csrf_value(client):
    with client.session_transaction() as session:
        return session["csrf_token"]


def csrf_headers(client):
    return {"X-CSRF-Token": csrf_value(client), "Origin": origin(client)}


def sign_in(client, *, code=TEST_OPERATOR_CODE):
    assert client.get("/login").status_code == 200
    return client.post("/login", data={"code": code}, headers=csrf_headers(client))


def signed_in_client(app):
    client = app.test_client()
    assert sign_in(client).status_code == 303
    return client


def active_operator(client):
    with client.session_transaction() as session:
        identifier = session["operator_session_id"]
    operator = client.application.extensions["documenter_operator"].active_session(identifier)
    assert operator is not None
    return operator
