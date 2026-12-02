"""Printable reports for clinic staff."""

from __future__ import annotations

from datetime import date

from clinic.repositories import DoctorRepository, PatientRepository
from clinic.services.booking import BookingService


class ReportService:
    def __init__(
        self,
        doctors: DoctorRepository,
        patients: PatientRepository,
        booking: BookingService,
    ) -> None:
        self._doctors = doctors
        self._patients = patients
        self._booking = booking

    def daily_schedule(self, doctor_id: int, day: date) -> str:
        """One line per booked appointment, e.g. '10:00-10:30 Asha Rao'."""
        doctor = self._doctors.get(doctor_id)
        lines = [f"Schedule for Dr. {doctor.name} on {day.isoformat()}"]
        appointments = self._booking.schedule_for_doctor(doctor_id, day)
        if not appointments:
            lines.append("No appointments")
        for appointment in appointments:
            patient = self._patients.get(appointment.patient_id)
            lines.append(
                f"{appointment.starts_at:%H:%M}-{appointment.ends_at:%H:%M} {patient.name}"
            )
        return "\n".join(lines)
