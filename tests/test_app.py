"""Backend tests for the Mergington High School activities API.

Tests follow the AAA pattern: Arrange, Act, Assert.
"""

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_get_activities_returns_all_activities():
    # Arrange: the API is already seeded with activities
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Basketball Team" in data
    assert "Science Club" in data
    assert len(data) == 9


def test_signup_success():
    # Arrange
    email = "test-signup-success@mergington.edu"
    # Act
    response = client.post(
        "/activities/Chess Club/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]
    assert email in client.get("/activities").json()["Chess Club"]["participants"]


def test_signup_duplicate_is_rejected():
    # Arrange: sign the student up once
    email = "test-signup-duplicate@mergington.edu"
    first = client.post("/activities/Chess Club/signup", params={"email": email})
    assert first.status_code == 200
    # Act: sign the same student up again
    response = client.post("/activities/Chess Club/signup", params={"email": email})
    # Assert
    assert response.status_code == 400
    assert "already signed up" in response.json()["detail"]


def test_signup_unknown_activity_returns_404():
    # Arrange
    email = "test-signup-404@mergington.edu"
    # Act
    response = client.post(
        "/activities/Nonexistent Club/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 404


def test_unregister_success():
    # Arrange: sign the student up first
    email = "test-unregister-success@mergington.edu"
    signup = client.post(
        "/activities/Drama Club/signup", params={"email": email}
    )
    assert signup.status_code == 200
    # Act
    response = client.delete(
        "/activities/Drama Club/unregister", params={"email": email}
    )
    # Assert
    assert response.status_code == 200
    assert email not in client.get("/activities").json()["Drama Club"]["participants"]


def test_unregister_not_signed_up_returns_400():
    # Arrange
    email = "test-unregister-400@mergington.edu"
    # Act
    response = client.delete(
        "/activities/Drama Club/unregister", params={"email": email}
    )
    # Assert
    assert response.status_code == 400


def test_unregister_unknown_activity_returns_404():
    # Arrange
    email = "test-unregister-404@mergington.edu"
    # Act
    response = client.delete(
        "/activities/Nonexistent Club/unregister", params={"email": email}
    )
    # Assert
    assert response.status_code == 404
