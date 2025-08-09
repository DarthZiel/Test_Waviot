import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def create_user():
    def make_user(**kwargs):
        data = {
            "username": "testuser",
            "password": "StrongPass123",
            "email": "test@example.com"
        }
        data.update(kwargs)
        return User.objects.create_user(**data)
    return make_user


@pytest.mark.django_db
def test_register_user(api_client):
    url = reverse("register")
    payload = {
        "username": "newuser",
        "password": "NewPass123",
        "password2": "NewPass123",
        "email": "newuser@example.com"
    }
    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username="newuser").exists()


@pytest.mark.django_db
def test_login_user(api_client, create_user):
    user = create_user()
    url = reverse("token_obtain_pair")
    payload = {
        "username": user.username,
        "password": "StrongPass123"
    }
    response = api_client.post(url, payload, format="json")

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_logout_user(api_client, create_user):
    user = create_user()
    login_url = reverse("token_obtain_pair")
    logout_url = reverse("logout")

    # Логинимся
    login_response = api_client.post(login_url, {
        "username": user.username,
        "password": "StrongPass123"
    }, format="json")
    refresh_token = login_response.data["refresh"]

    # Авторизация
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}")

    # Выход
    logout_response = api_client.post(logout_url, {"refresh": refresh_token}, format="json")

    assert logout_response.status_code == status.HTTP_205_RESET_CONTENT


@pytest.mark.django_db
def test_logout_without_token(api_client, create_user):
    user = create_user()
    login_url = reverse("token_obtain_pair")
    logout_url = reverse("logout")

    login_response = api_client.post(login_url, {
        "username": user.username,
        "password": "StrongPass123"
    }, format="json")

    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}")
    logout_response = api_client.post(logout_url, {}, format="json")

    assert logout_response.status_code == status.HTTP_400_BAD_REQUEST
    assert logout_response.data["detail"] == "Refresh token required."
