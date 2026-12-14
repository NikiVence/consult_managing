import pytest
from django.urls import reverse


@pytest.mark.parametrize("name", ["profile", "booking_create", "booking_list"])
def test_guest(client, name):
    url = reverse(name)
    assert client.get(url).url == reverse("login") + "?next=" + url


def test_detail(client, student, booking):
    client.force_login(student)
    response = client.get(booking.get_absolute_url())
    assert response.status_code == 200
    assert response.context["booking"] == booking
    assert "Карточка записи" in response.context["title"]
    assert client.get("/bookings/999999/").status_code == 404
