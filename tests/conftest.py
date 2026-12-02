from datetime import datetime

import pytest

from clinic import Clinic

# Monday 2 March 2026, 08:00. Tests pass "now" explicitly; the code never reads the system clock.
NOW = datetime(2026, 3, 2, 8, 0)


@pytest.fixture
def clinic():
    c = Clinic.create()
    yield c
    c.close()


@pytest.fixture
def doctor(clinic):
    return clinic.registration.register_doctor("Meera Iyer", "Cardiology")


@pytest.fixture
def other_doctor(clinic):
    return clinic.registration.register_doctor("Arjun Nair", "Dermatology")


@pytest.fixture
def patient(clinic):
    return clinic.registration.register_patient("Asha Rao", "asha@example.com", "9876543210")


@pytest.fixture
def other_patient(clinic):
    return clinic.registration.register_patient("Ravi Kumar", "ravi@example.com", "9123456780")
