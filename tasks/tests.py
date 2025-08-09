import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from tasks.models import Task

User = get_user_model()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def create_user(db):
    def make_user(**kwargs):
        data = {
            "username": "user",
            "password": "Pass12345",
            "email": "user@example.com"
        }
        data.update(kwargs)
        return User.objects.create_user(**data)
    return make_user

@pytest.fixture
def auth_client(api_client, create_user):
    user = create_user(username="authuser", email="auth@example.com")
    api_client.force_authenticate(user=user)
    return api_client, user

@pytest.fixture
def create_task():
    def make_task(user, **kwargs):
        data = {
            "title": "Test Task",
            "description": "Some description",
            "status": "pending"
        }
        data.update(kwargs)
        return Task.objects.create(user=user, **data)
    return make_task


@pytest.mark.django_db
def test_list_tasks(auth_client, create_task):
    client, user = auth_client
    create_task(user, title="Task 1")
    create_task(user, title="Task 2")

    url = reverse("task-list")
    response = client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 2
    assert len(response.data["results"]) == 2
    titles = {task["title"] for task in response.data["results"]}
    assert titles == {"Task 1", "Task 2"}


@pytest.mark.django_db
def test_filter_tasks_by_status(auth_client, create_task):
    client, user = auth_client
    create_task(user, title="Pending task", status="pending")
    create_task(user, title="Done task", status="done")

    url = reverse("task-list")
    response = client.get(url, {"status": "done"})

    assert response.status_code == status.HTTP_200_OK
    assert response.data["count"] == 1
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["title"] == "Done task"


@pytest.mark.django_db
def test_create_task(auth_client):
    client, _ = auth_client
    url = reverse("task-list")
    payload = {
        "title": "New Task",
        "description": "Details",
        "status": "pending"
    }

    response = client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert Task.objects.filter(title="New Task").exists()


@pytest.mark.django_db
def test_update_task(auth_client, create_task):
    client, user = auth_client
    task = create_task(user, title="Old title")

    url = reverse("task-detail", args=[task.id])
    response = client.patch(url, {"title": "Updated title"}, format="json")

    assert response.status_code == status.HTTP_200_OK
    task.refresh_from_db()
    assert task.title == "Updated title"


@pytest.mark.django_db
def test_delete_task(auth_client, create_task):
    client, user = auth_client
    task = create_task(user)

    url = reverse("task-detail", args=[task.id])
    response = client.delete(url)

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert not Task.objects.filter(id=task.id).exists()


@pytest.mark.django_db
def test_user_cannot_access_others_tasks(auth_client, create_user, create_task):
    client, _ = auth_client
    other_user = create_user(username="other")
    other_task = create_task(other_user)

    url = reverse("task-detail", args=[other_task.id])
    response = client.get(url)

    assert response.status_code == status.HTTP_404_NOT_FOUND
