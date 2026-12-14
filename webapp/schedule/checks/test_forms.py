import pytest
from django.utils import timezone
from schedule.forms import BookingForm


@pytest.mark.parametrize(
    "minutes, valid", [(14, False), (15, True), (90, True), (91, False)]
)
def test_duration(student, slot, minutes, valid):
    data = {"consultation": slot.pk, "duration_minutes": minutes}
    assert BookingForm(data, student=student).is_valid() == valid


def test_edit(student, other, slot, booking):
    data = {"consultation": slot.pk, "duration_minutes": 60}
    assert BookingForm(data, student=student, instance=booking).is_valid()
    assert not BookingForm(data, student=other).is_valid()
    slot.starts_at = timezone.now()
    slot.save()
    assert not BookingForm(data, student=student, instance=booking).is_valid()
