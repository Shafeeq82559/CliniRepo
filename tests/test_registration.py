import pytest

from clinic.errors import DoctorNotFound, DuplicatePatient, PatientNotFound, ValidationError


def test_register_doctor(clinic):
    doctor = clinic.registration.register_doctor("  Meera Iyer ", "Cardiology")
    assert doctor.id > 0
    assert doctor.name == "Meera Iyer"
    assert clinic.doctors.get(doctor.id) == doctor


def test_doctor_requires_name_and_specialty(clinic):
    with pytest.raises(ValidationError):
        clinic.registration.register_doctor("   ", "Cardiology")
    with pytest.raises(ValidationError):
        clinic.registration.register_doctor("Meera Iyer", "")


def test_doctors_listed_by_name(clinic):
    clinic.registration.register_doctor("Zoya Khan", "ENT")
    clinic.registration.register_doctor("Arjun Nair", "Dermatology")
    assert [d.name for d in clinic.doctors.all()] == ["Arjun Nair", "Zoya Khan"]


def test_register_patient(clinic):
    patient = clinic.registration.register_patient("Asha Rao", " asha@example.com ", "9876543210")
    assert patient.email == "asha@example.com"
    assert clinic.patients.get(patient.id) == patient


@pytest.mark.parametrize("email", ["asha", "asha@", "asha@example", "as ha@example.com"])
def test_patient_email_must_be_valid(clinic, email):
    with pytest.raises(ValidationError):
        clinic.registration.register_patient("Asha Rao", email, "9876543210")


@pytest.mark.parametrize("phone", ["12345", "98765432101", "98765x3210"])
def test_patient_phone_must_be_10_digits(clinic, phone):
    with pytest.raises(ValidationError):
        clinic.registration.register_patient("Asha Rao", "asha@example.com", phone)


def test_duplicate_patient_email_rejected(clinic, patient):
    with pytest.raises(DuplicatePatient):
        clinic.registration.register_patient("Someone Else", "asha@example.com", "9000000000")


def test_unknown_ids_raise_not_found(clinic):
    with pytest.raises(DoctorNotFound):
        clinic.doctors.get(999)
    with pytest.raises(PatientNotFound):
        clinic.patients.get(999)
