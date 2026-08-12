from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_get_activities_returns_activity_list():
    response = client.get("/activities")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    assert "Chess Club" in response.json()


def test_signup_rejects_duplicate_registration():
    activity_name = "Chess Club"
    email = "duplicate.student@mergington.edu"

    first_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert first_response.status_code == 200

    second_response = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Student is already signed up"


def test_signup_rejects_when_activity_is_full():
    activity_name = "Gym Class"
    email = "new.student@mergington.edu"

    activity = client.get("/activities").json()[activity_name]
    for index in range(activity["max_participants"] - len(activity["participants"])):
        unique_email = f"student{index}@mergington.edu"
        response = client.post(f"/activities/{activity_name}/signup?email={unique_email}")
        assert response.status_code == 200

    full_response = client.post(f"/activities/{activity_name}/signup?email={email}")

    assert full_response.status_code == 400
    assert full_response.json()["detail"] == "Activity is full"


def test_unregister_removes_existing_participant():
    activity_name = "Programming Class"
    email = "temp.unregister@mergington.edu"

    signup_response = client.post(f"/activities/{activity_name}/signup?email={email}")
    assert signup_response.status_code == 200

    unregister_response = client.delete(f"/activities/{activity_name}/participants?email={email}")
    assert unregister_response.status_code == 200

    participants = client.get("/activities").json()[activity_name]["participants"]
    assert email not in participants
