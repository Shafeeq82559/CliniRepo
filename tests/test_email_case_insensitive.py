import pytest

from clinic.errors import DuplicatePatient


def test_register_patient_with_different_case_raises_duplicate(clinic):
    """Registering 'asha@example.com' then 'Asha@Example.COM' should raise DuplicatePatient."""
    clinic.registration.register_patient("Asha Rao", "asha@example.com", "9876543210")
    with pytest.raises(DuplicatePatient):
        clinic.registration.register_patient("Asha Rao", "Asha@Example.COM", "9876543210")


def test_register_patient_with_uppercase_raises_duplicate(clinic):
    """Registering 'asha@example.com' then 'ASHA@EXAMPLE.COM' should raise DuplicatePatient."""
    clinic.registration.register_patient("Asha Rao", "asha@example.com", "9876543210")
    with pytest.raises(DuplicatePatient):
        clinic.registration.register_patient("Asha Rao", "ASHA@EXAMPLE.COM", "9876543210")


def test_register_patient_different_emails_allowed(clinic):
    """Different email addresses (not just case differences) should be allowed."""
    clinic.registration.register_patient("Asha Rao", "asha@example.com", "9876543210")
    other = clinic.registration.register_patient("Ravi Kumar", "asha@example.org", "9123456780")
    assert other.email == "asha@example.org"
