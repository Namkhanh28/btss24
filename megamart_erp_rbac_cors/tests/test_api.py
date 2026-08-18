from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_staff_denied_system_settings():
    response = client.get(
        "/api/v1/system/settings",
        headers={"X-User-Role": "STAFF"},
    )

    assert response.status_code == 403
    assert response.json() == {
        "error": "Permission Denied"
    }


def test_admin_allowed_system_settings():
    response = client.get(
        "/api/v1/system/settings",
        headers={"X-User-Role": "ADMIN"},
    )

    assert response.status_code == 200


def test_hr_denied_system_settings():
    response = client.get(
        "/api/v1/system/settings",
        headers={"X-User-Role": "HR"},
    )

    assert response.status_code == 403


def test_staff_allowed_profile():
    response = client.get(
        "/api/v1/profile",
        headers={"X-User-Role": "STAFF"},
    )

    assert response.status_code == 200


def test_hr_allowed_salary():
    response = client.get(
        "/api/v1/salary/modify",
        headers={"X-User-Role": "HR"},
    )

    assert response.status_code == 200


def test_staff_denied_salary():
    response = client.get(
        "/api/v1/salary/modify",
        headers={"X-User-Role": "STAFF"},
    )

    assert response.status_code == 403


def test_no_role_denied():
    response = client.get("/api/v1/system/settings")

    assert response.status_code == 403



def test_valid_cors_origin():
    response = client.get(
        "/api/v1/profile",
        headers={
            "Origin": "https://internal.megamart.com",
            "X-User-Role": "STAFF",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers.get("access-control-allow-origin")
        == "https://internal.megamart.com"
    )


def test_invalid_cors_origin():
    response = client.get(
        "/api/v1/profile",
        headers={
            "Origin": "https://evil-attacker.xyz",
            "X-User-Role": "STAFF",
        },
    )

    assert response.status_code == 200

    assert (
        "access-control-allow-origin"
        not in response.headers
    )


def test_cors_preflight_valid_origin():
    response = client.options(
        "/api/v1/profile",
        headers={
            "Origin": "https://internal.megamart.com",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "X-User-Role",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers.get("access-control-allow-origin")
        == "https://internal.megamart.com"
    )


def test_cors_preflight_invalid_origin():
    response = client.options(
        "/api/v1/profile",
        headers={
            "Origin": "https://evil-attacker.xyz",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "X-User-Role",
        },
    )

    assert (
        response.headers.get("access-control-allow-origin")
        != "https://evil-attacker.xyz"
    )


def test_health_without_role():
    response = client.get("/health")

    assert response.status_code == 200
