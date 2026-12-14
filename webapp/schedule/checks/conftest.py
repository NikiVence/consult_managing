from datetime import timedelta

import pytest
from django.utils import timezone

from schedule.models import Consultation, User
from schedule.services import reserve


@pytest.fixture
def student(db):
    return User.objects.create_user(username="nikita")


@pytest.fixture
def other(db):
    return User.objects.create_user(username="maria")


@pytest.fixture
def slot(db):
    teacher = User.objects.create_user(username="anna", role="teacher")
    return Consultation.objects.create(
        teacher=teacher,
        topic="ORM",
        starts_at=timezone.now() + timedelta(days=1),
    )


@pytest.fixture
def booking(student, slot):
    return reserve(student, slot.pk, 45)
