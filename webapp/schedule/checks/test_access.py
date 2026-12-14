import pytest
from django.urls import reverse


@pytest.mark.parametrize("suffix", ["", "edit/", "cancel/"])
def test_private(client, other, booking, suffix):
    client.force_login(other)
    url = booking.get_absolute_url() + suffix
    request = client.post if suffix == "cancel/" else client.get
    assert request(url).status_code == 404
    booking.refresh_from_db()
    assert booking.status == "active"
    page = client.get(reverse("booking_list"), {"q": "ORM"})
    assert not page.context["object_list"]
