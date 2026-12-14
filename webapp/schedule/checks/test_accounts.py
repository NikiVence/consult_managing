import re

import pytest
from django.urls import reverse
from schedule.models import User


@pytest.mark.django_db
def test_signup(client):
    password = "Frost!826wind"
    data = dict(
        username="reader",
        email="reader@example.org",
        password1=password,
        password2=password,
        role="teacher",
    )
    assert client.post(reverse("signup"), data).url == reverse("signup_done")
    user = User.objects.get(username="reader")
    assert user.check_password(password) and user.password != password
    assert user.role == "student"
    data["username"] = "duplicate"
    assert "email" in client.post(reverse("signup"), data).context["form"].errors
    client.post(reverse("login"), dict(username=user.username, password=password))
    assert client.get(reverse("profile")).status_code == 200
    client.post(
        reverse("profile"),
        dict(email=user.email, first_name="Аня", username="fake", is_staff=True),
    )
    user.refresh_from_db()
    assert user.username == "reader" and not user.is_staff
    assert user.first_name == "Аня"
    assert client.get(reverse("logout")).status_code == 405
    client.post(reverse("logout"))
    assert client.get(reverse("profile")).status_code == 302


def test_reset(student, client, mailoutbox):
    student.email = "a@example.org"
    student.set_password("First!987test")
    student.save()
    client.post(reverse("password_reset"), {"email": student.email})
    link = re.search(r"/accounts/reset/[^\s]+", mailoutbox[0].body)[0]
    target = client.get(link).url
    password = "Winter!3notes"
    client.post(target, dict(new_password1=password, new_password2=password))
    student.refresh_from_db()
    assert student.check_password(password)
    assert not client.get(link).context["validlink"]
