"""Tests for registration, login, JWT authentication, profile CRUD, and user data isolation."""


def _register_user(client, name: str, email: str, password: str = "TestPass123"):
    resp = client.post(
        "/api/v1/auth/register",
        json={"full_name": name, "email": email, "password": password},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_registration_login_and_auth_guards(test_client):
    client, _ = test_client

    # Unauthenticated private access fails with 401
    assert client.get("/api/v1/profile").status_code == 401
    assert client.get("/api/v1/applications").status_code == 401

    # Register user
    reg = _register_user(client, "Aarav Verma", "aarav@example.com")
    assert "access_token" in reg
    assert reg["user"]["email"] == "aarav@example.com"

    # Duplicate email fails with 409
    dup = client.post(
        "/api/v1/auth/register",
        json={"full_name": "Dup", "email": "aarav@example.com", "password": "TestPass123"},
    )
    assert dup.status_code == 409

    # Wrong password rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "aarav@example.com", "password": "WrongPassword1"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds
    good_login = client.post(
        "/api/v1/auth/login",
        json={"email": "aarav@example.com", "password": "TestPass123"},
    )
    assert good_login.status_code == 200
    token = good_login.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "aarav@example.com"


def test_profile_crud_and_completion_score(test_client):
    client, _ = test_client
    reg = _register_user(client, "Priya Nair", "priya@example.com")
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    initial = client.get("/api/v1/profile", headers=headers)
    assert initial.status_code == 200
    assert initial.json()["profile_completion_percentage"] < 50

    update_payload = {
        "full_name": "Priya Nair",
        "email": "priya@example.com",
        "country": "India",
        "state": "Karnataka",
        "city": "Bengaluru",
        "college_name": "RVCE Bengaluru",
        "degree": "B.Tech",
        "branch": "Artificial Intelligence and Machine Learning",
        "current_semester": 7,
        "graduation_year": 2027,
        "cgpa_or_percentage": "8.9 CGPA",
        "experience_level": "Fresher",
        "years_of_experience": 0.0,
        "work_authorization": "Authorized to work in India",
        "career_preferences": {
            "employment_types": ["Internship", "Full-time"],
            "work_modes": ["Remote", "Hybrid"],
            "preferred_countries": ["India", "Germany"],
            "preferred_cities": ["Bengaluru"],
            "target_roles": ["ML Engineer", "Data Scientist"],
            "expected_salary": "10 LPA",
        },
        "bio": "AIML final-year student building NLP pipelines.",
        "skills": [
            {"category": "programming_language", "name": "Python", "proficiency": "Advanced"},
            {"category": "framework", "name": "PyTorch", "proficiency": "Intermediate"},
            {"category": "database", "name": "PostgreSQL", "proficiency": "Intermediate"},
        ],
    }

    updated = client.put("/api/v1/profile", json=update_payload, headers=headers)
    assert updated.status_code == 200
    body = updated.json()
    assert body["branch"] == "Artificial Intelligence and Machine Learning"
    assert len(body["skills"]) == 3
    assert body["profile_completion_percentage"] == 100


def test_user_data_isolation_across_accounts(test_client):
    client, _ = test_client
    user_a = _register_user(client, "User A", "usera@example.com")
    user_b = _register_user(client, "User B", "userb@example.com")
    headers_a = {"Authorization": f"Bearer {user_a['access_token']}"}
    headers_b = {"Authorization": f"Bearer {user_b['access_token']}"}

    # User A logs an application
    app_resp = client.post(
        "/api/v1/applications",
        json={
            "company_name": "Google",
            "job_role": "STEP Intern",
            "status": "Applied",
        },
        headers=headers_a,
    )
    assert app_resp.status_code == 201
    app_id = app_resp.json()["id"]

    # User B cannot see, update, or delete User A's application
    list_b = client.get("/api/v1/applications", headers=headers_b)
    assert list_b.status_code == 200
    assert list_b.json() == []

    patch_b = client.patch(
        f"/api/v1/applications/{app_id}",
        json={"status": "Rejected"},
        headers=headers_b,
    )
    assert patch_b.status_code == 404

    del_b = client.delete(f"/api/v1/applications/{app_id}", headers=headers_b)
    assert del_b.status_code == 404
