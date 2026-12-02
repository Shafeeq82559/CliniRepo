"""Booking, cancelling and viewing appointments."""

from __future__ import annotations

from datetime import date, datetime, timedelta

from clinic.errors import AppointmentNotActive, SlotUnavailable, ValidationError
from clinic.models import Appointment, AppointmentStatus
from clinic.repositories import AppointmentRepository, DoctorRepository, PatientRepository

SLOT_MINUTES = 15
MIN_DURATION_MINUTES = 15
MAX_DURATION_MINUTES = 120


class BookingService:
    def __init__(
        self,
        doctors: DoctorRepository,
        patients: PatientRepository,
        appointments: AppointmentRepository,
    ) -> None:
        self._doctors = doctors
        self._patients = patients
        self._appointments = appointments

    # --- booking -----------------------------------------------------------

    def book(
        self,
        patient_id: int,
        doctor_id: int,
        starts_at: datetime,
        duration_minutes: int,
        now: datetime,
    ) -> Appointment:
        """Book an appointment. `now` is the current time, passed in by the caller."""
        self._patients.get(patient_id)
        self._doctors.get(doctor_id)
        self._validate_time(starts_at, duration_minutes, now)
        if self._appointments.doctor_has_booking_at(doctor_id, starts_at):
            raise SlotUnavailable(f"doctor {doctor_id} is already booked at {starts_at:%Y-%m-%d %H:%M}")
        ends_at = starts_at + timedelta(minutes=duration_minutes)
        return self._appointments.add(doctor_id, patient_id, starts_at, ends_at, created_at=now)

    @staticmethod
    def _validate_time(starts_at: datetime, duration_minutes: int, now: datetime) -> None:
        if starts_at <= now:
            raise ValidationError("appointments must start in the future")
        if starts_at.second or starts_at.microsecond or starts_at.minute % SLOT_MINUTES:
            raise ValidationError(f"appointments must start on a {SLOT_MINUTES}-minute boundary")
        if (
            duration_minutes % SLOT_MINUTES
            or not MIN_DURATION_MINUTES <= duration_minutes <= MAX_DURATION_MINUTES
        ):
            raise ValidationError(
                f"duration must be a multiple of {SLOT_MINUTES} between "
                f"{MIN_DURATION_MINUTES} and {MAX_DURATION_MINUTES} minutes"
            )

    # --- status changes ----------------------------------------------------

    def cancel(self, appointment_id: int, now: datetime) -> Appointment:
        appointment = self._require_booked(appointment_id)
        return self._appointments.set_status(appointment.id, AppointmentStatus.CANCELLED)

    def complete(self, appointment_id: int) -> Appointment:
        appointment = self._require_booked(appointment_id)
        return self._appointments.set_status(appointment.id, AppointmentStatus.COMPLETED)

    def _require_booked(self, appointment_id: int) -> Appointment:
        appointment = self._appointments.get(appointment_id)
        if appointment.status is not AppointmentStatus.BOOKED:
            raise AppointmentNotActive(f"appointment {appointment_id} is {appointment.status.value}")
        return appointment

    # --- views -------------------------------------------------------------

    def schedule_for_doctor(self, doctor_id: int, day: date) -> list[Appointment]:
        """Booked appointments for a doctor on one day, earliest first."""
        self._doctors.get(doctor_id)
        return [
            a
            for a in self._appointments.for_doctor_on(doctor_id, day)
            if a.status is AppointmentStatus.BOOKED
        ]

    def upcoming_for_patient(self, patient_id: int, now: datetime) -> list[Appointment]:
        """Booked appointments for a patient that start at or after `now`, earliest first."""
        self._patients.get(patient_id)
        return [
            a
            for a in self._appointments.for_patient(patient_id)
            if a.status is AppointmentStatus.BOOKED and a.starts_at >= now
        ]
