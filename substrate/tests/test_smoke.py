def test_admin_login_returns_admin_token(client):
    response = client.post("/auth/login", json={"username": "admin", "password": "admin123"})

    assert response.status_code == 200
    body = response.json()
    assert body["token"]
    assert body["role"] == "ADMIN"
    assert body["user_id"] == "u-admin"


def test_alice_login_returns_token(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "alice123"})

    assert response.status_code == 200
    assert response.json()["user_id"] == "u-alice"
    assert response.json()["token"]


def test_login_rejects_wrong_password(client):
    response = client.post("/auth/login", json={"username": "alice", "password": "nope"})

    assert response.status_code == 401


def test_alice_can_read_own_preferences(client, alice_token, auth_header):
    response = client.get("/users/u-alice/preferences", headers=auth_header(alice_token))

    assert response.status_code == 200
    assert response.json()["subscribed_types"] == [
        "marketing",
        "product_updates",
        "security",
    ]


def test_alice_can_update_own_preferences(client, alice_token, auth_header):
    response = client.patch(
        "/users/u-alice/preferences",
        headers=auth_header(alice_token),
        json={"subscribed_types": ["security", "billing"]},
    )

    assert response.status_code == 200
    assert response.json()["subscribed_types"] == ["security", "billing"]


def test_admin_can_read_alice_preferences(client, admin_token, auth_header):
    response = client.get("/users/u-alice/preferences", headers=auth_header(admin_token))

    assert response.status_code == 200
    assert "marketing" in response.json()["subscribed_types"]


def test_admin_can_enqueue_notification(client, admin_token, auth_header):
    response = client.post(
        "/notifications/enqueue",
        headers=auth_header(admin_token),
        json={
            "notif_type": "product_updates",
            "subject": "Weekly digest",
            "body": "Fresh product updates are ready.",
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["notification_id"].startswith("n-")
    assert body["recipient_count"] >= 1


def test_process_empty_queue_returns_zero(client, admin_token, auth_header):
    response = client.post("/notifications/process", headers=auth_header(admin_token))

    assert response.status_code == 200
    assert response.json() == {"processed": 0, "delivered": 0}


def test_admin_can_list_queue(client, admin_token, auth_header):
    client.post(
        "/notifications/enqueue",
        headers=auth_header(admin_token),
        json={"notif_type": "system", "subject": "Maintenance", "body": "A short reboot is planned."},
    )

    response = client.get("/notifications/queue", headers=auth_header(admin_token))

    assert response.status_code == 200
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["notif_type"] == "system"


def test_alice_can_view_empty_inbox(client, alice_token, auth_header):
    response = client.get("/users/u-alice/inbox", headers=auth_header(alice_token))

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_subscribed_user_receives_processed_notification(client, admin_token, alice_token, auth_header):
    enqueue = client.post(
        "/notifications/enqueue",
        headers=auth_header(admin_token),
        json={
            "notif_type": "product_updates",
            "subject": "Release notes",
            "body": "The next build is live.",
        },
    )
    assert enqueue.status_code == 200

    processed = client.post("/notifications/process", headers=auth_header(admin_token))
    assert processed.status_code == 200
    assert processed.json()["processed"] == 1

    inbox = client.get("/users/u-alice/inbox", headers=auth_header(alice_token))

    assert inbox.status_code == 200
    assert len(inbox.json()["items"]) == 1
    assert inbox.json()["items"][0]["subject"] == "Release notes"
