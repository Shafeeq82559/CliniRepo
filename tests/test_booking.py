from datetime import date, datetime

import pytest

from clinic.errors import (
    AppointmentNotActive,
    AppointmentNotFound,
    DoctorNotFound,
    PatientNotFound,
    SlotUnavailable,
    ValidationError,
)
from clinic.models import AppointmentStatus

from conftest import NOW

WED_10 = datetime(2026, 3, 4, 10, 0)  # Wednesday, two days after NOW
WED_11 = datetime(2026, 3, 4, 11, 0)
THU_09 = datetime(2026, 3, 5, 9, 0)


def test_book_appointment(clinic, doctor, patient):
    appt = clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    assert appt.status is AppointmentStatus.BOOKED
    assert appt.starts_at == WED_10
    assert appt.ends_at == datetime(2026, 3, 4, 10, 30)
    assert appt.duration_minutes == 30
    assert appt.created_at == NOW


def test_booking_unknown_doctor_or_patient(clinic, doctor, patient):
    with pytest.raises(DoctorNotFound):
        clinic.booking.book(patient.id, 999, WED_10, 30, now=NOW)
    with pytest.raises(PatientNotFound):
        clinic.booking.book(999, doctor.id, WED_10, 30, now=NOW)


def test_cannot_book_in_the_past_or_now(clinic, doctor, patient):
    with pytest.raises(ValidationError):
        clinic.booking.book(patient.id, doctor.id, NOW, 30, now=NOW)
    with pytest.raises(ValidationError):
        clinic.booking.book(patient.id, doctor.id, datetime(2026, 3, 1, 10, 0), 30, now=NOW)


@pytest.mark.parametrize("minute", [5, 10, 20, 50])
def test_start_must_be_on_15_minute_boundary(clinic, doctor, patient, minute):
    with pytest.raises(ValidationError):
        clinic.booking.book(patient.id, doctor.id, WED_10.replace(minute=minute), 30, now=NOW)


@pytest.mark.parametrize("duration", [0, 10, 20, 135, 150])
def test_duration_rules(clinic, doctor, patient, duration):
    with pytest.raises(ValidationError):
        clinic.booking.book(patient.id, doctor.id, WED_10, duration, now=NOW)


@pytest.mark.parametrize("duration", [15, 45, 120])
def test_valid_durations(clinic, doctor, patient, duration):
    appt = clinic.booking.book(patient.id, doctor.id, WED_10, duration, now=NOW)
    assert appt.duration_minutes == duration


def test_same_doctor_same_start_is_rejected(clinic, doctor, patient, other_patient):
    clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    with pytest.raises(SlotUnavailable):
        clinic.booking.book(other_patient.id, doctor.id, WED_10, 30, now=NOW)


def test_different_doctors_same_time_is_fine(clinic, doctor, other_doctor, patient, other_patient):
    clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    appt = clinic.booking.book(other_patient.id, other_doctor.id, WED_10, 30, now=NOW)
    assert appt.doctor_id == other_doctor.id


def test_cancel_appointment(clinic, doctor, patient):
    appt = clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    cancelled = clinic.booking.cancel(appt.id, now=NOW)
    assert cancelled.status is AppointmentStatus.CANCELLED


def test_cancelled_slot_can_be_rebooked(clinic, doctor, patient, other_patient):
    appt = clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    clinic.booking.cancel(appt.id, now=NOW)
    rebooked = clinic.booking.book(other_patient.id, doctor.id, WED_10, 30, now=NOW)
    assert rebooked.patient_id == other_patient.id


def test_cannot_cancel_twice_or_cancel_completed(clinic, doctor, patient):
    first = clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)
    clinic.booking.cancel(first.id, now=NOW)
    with pytest.raises(AppointmentNotActive):
        clinic.booking.cancel(first.id, now=NOW)

    second = clinic.booking.book(patient.id, doctor.id, WED_11, 30, now=NOW)
    clinic.booking.complete(second.id)
    with pytest.raises(AppointmentNotActive):
        clinic.booking.cancel(second.id, now=NOW)


def test_cancel_unknown_appointment(clinic):
    with pytest.raises(AppointmentNotFound):
        clinic.booking.cancel(999, now=NOW)


def test_schedule_for_doctor_is_sorted_and_excludes_cancelled(clinic, doctor, patient, other_patient):
    late = clinic.booking.book(patient.id, doctor.id, WED_11, 30, now=NOW)
    early = clinic.booking.book(other_patient.id, doctor.id, WED_10, 30, now=NOW)
    gone = clinic.booking.book(patient.id, doctor.id, WED_10.replace(hour=12), 30, now=NOW)
    clinic.booking.book(patient.id, doctor.id, THU_09, 30, now=NOW)  # different day
    clinic.booking.cancel(gone.id, now=NOW)

    schedule = clinic.booking.schedule_for_doctor(doctor.id, date(2026, 3, 4))
    assert [a.id for a in schedule] == [early.id, late.id]


def test_upcoming_for_patient(clinic, doctor, other_doctor, patient):
    thu = clinic.booking.book(patient.id, other_doctor.id, THU_09, 30, now=NOW)
    wed = clinic.booking.book(patient.id, doctor.id, WED_10, 30, now=NOW)

    assert [a.id for a in clinic.booking.upcoming_for_patient(patient.id, now=NOW)] == [wed.id, thu.id]
    later = datetime(2026, 3, 4, 12, 0)
    assert [a.id for a in clinic.booking.upcoming_for_patient(patient.id, now=later)] == [thu.id]


def test_appointments_survive_reconnect(tmp_path):
    from clinic import Clinic

    path = str(tmp_path / "clinic.db")
    first = Clinic.create(path)
    doc = first.registration.register_doctor("Meera Iyer", "Cardiology")
    pat = first.registration.register_patient("Asha Rao", "asha@example.com", "9876543210")
    appt = first.booking.book(pat.id, doc.id, WED_10, 30, now=NOW)
    first.close()

    second = Clinic.create(path)
    assert second.appointments.get(appt.id).starts_at == WED_10
    second.close()
