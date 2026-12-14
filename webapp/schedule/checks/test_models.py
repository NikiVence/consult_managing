from schedule.models import Booking


def test_manager(booking, student, slot):
    assert booking.student == student
    assert booking.consultation == slot
    assert str(student) in str(booking)
    assert Booking.objects.active().for_user(student).get() == booking
    assert Booking.objects.for_user(slot.teacher).get() == booking
    booking.cancel(student)
    assert not Booking.objects.active().exists()
