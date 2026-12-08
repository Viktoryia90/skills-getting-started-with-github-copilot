from src.app import activities


def test_get_activities_returns_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_student_to_activity(client):
    response = client.post(
        "/activities/Basketball%20Club/signup",
        params={"email": "student@example.edu"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Signed up student@example.edu for Basketball Club"
    assert "student@example.edu" in activities["Basketball Club"]["participants"]


def test_signup_rejects_duplicate_registration(client):
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "michael@mergington.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"


def test_signup_rejects_unknown_activity(client):
    response = client.post(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_rejects_full_activity(client):
    activity = activities["Basketball Club"]
    activity["max_participants"] = 1
    activity["participants"] = ["existing@example.edu"]

    response = client.post(
        "/activities/Basketball%20Club/signup",
        params={"email": "student@example.edu"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Activity is full"


def test_unregister_removes_student_from_activity(client):
    email = "student@example.edu"
    activities["Basketball Club"]["participants"] = [email]

    response = client.delete(
        "/activities/Basketball%20Club/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Unregistered student@example.edu from Basketball Club"
    assert email not in activities["Basketball Club"]["participants"]


def test_unregister_removes_duplicate_registrations(client):
    email = "student@example.edu"
    activities["Basketball Club"]["participants"] = [email, email]

    response = client.delete(
        "/activities/Basketball%20Club/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert email not in activities["Basketball Club"]["participants"]


def test_unregister_rejects_unknown_activity(client):
    response = client.delete(
        "/activities/Unknown%20Club/signup",
        params={"email": "student@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_student_not_signed_up(client):
    response = client.delete(
        "/activities/Basketball%20Club/signup",
        params={"email": "student@example.edu"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
