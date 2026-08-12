def test_get_activities_returns_expected_shape(client):
    response = client.get("/activities")

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, dict)
    assert "Chess Club" in payload
    assert "participants" in payload["Chess Club"]


def test_signup_adds_participant(client):
    activity_name = "Programming Class"
    email = "new.student@mergington.edu"

    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"

    activities = client.get("/activities").json()
    assert email in activities[activity_name]["participants"]


def test_signup_rejects_duplicate_registration(client):
    activity_name = "Chess Club"
    email = "duplicate.student@mergington.edu"

    first_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert first_response.status_code == 200

    second_response = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Student is already signed up"


def test_signup_rejects_when_activity_is_full(client):
    activity_name = "Gym Class"
    activity = client.get("/activities").json()[activity_name]

    for index in range(activity["max_participants"] - len(activity["participants"])):
        unique_email = f"student{index}@mergington.edu"
        response = client.post(f"/activities/{activity_name}/signup?email={unique_email}")
        assert response.status_code == 200

    full_response = client.post(f"/activities/{activity_name}/signup?email=new.student@mergington.edu")

    assert full_response.status_code == 400
    assert full_response.json()["detail"] == "Activity is full"


def test_signup_rejects_unknown_activity(client):
    response = client.post("/activities/Unknown Club/signup?email=user@mergington.edu")

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant(client):
    activity_name = "Programming Class"
    email = "temp.unregister@mergington.edu"

    signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup_response.status_code == 200

    unregister_response = client.delete(f"/activities/{activity_name}/participants?email={email}")

    assert unregister_response.status_code == 200
    assert unregister_response.json()["message"] == f"Unregistered {email} from {activity_name}"

    activities = client.get("/activities").json()
    assert email not in activities[activity_name]["participants"]


def test_unregister_rejects_missing_participant(client):
    response = client.delete("/activities/Chess Club/participants?email=missing@mergington.edu")

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"