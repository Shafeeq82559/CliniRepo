from datetime import date, datetime

from conftest import NOW

DAY = date(2026, 3, 4)


def test_empty_schedule(clinic, doctor):
    report = clinic.reports.daily_schedule(doctor.id, DAY)
    assert report == "Schedule for Dr. Meera Iyer on 2026-03-04\nNo appointments"


def test_schedule_lists_booked_appointments_in_order(clinic, doctor, patient, other_patient):
    clinic.booking.book(patient.id, doctor.id, datetime(2026, 3, 4, 11, 0), 45, now=NOW)
    clinic.booking.book(other_patient.id, doctor.id, datetime(2026, 3, 4, 9, 30), 30, now=NOW)

    report = clinic.reports.daily_schedule(doctor.id, DAY)
    assert report.splitlines() == [
        "Schedule for Dr. Meera Iyer on 2026-03-04",
        "09:30-10:00 Ravi Kumar",
        "11:00-11:45 Asha Rao",
    ]


def test_cancelled_appointments_not_in_report(clinic, doctor, patient):
    appt = clinic.booking.book(patient.id, doctor.id, datetime(2026, 3, 4, 9, 30), 30, now=NOW)
    clinic.booking.cancel(appt.id, now=NOW)
    assert "No appointments" in clinic.reports.daily_schedule(doctor.id, DAY)
