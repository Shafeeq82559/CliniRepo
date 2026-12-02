"""Registering doctors and patients."""

from __future__ import annotations

import re

from clinic.errors import DuplicatePatient, ValidationError
from clinic.models import Doctor, Patient
from clinic.repositories import DoctorRepository, PatientRepository

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_DIGITS = 10


class RegistrationService:
    def __init__(self, doctors: DoctorRepository, patients: PatientRepository) -> None:
        self._doctors = doctors
        self._patients = patients

    def register_doctor(self, name: str, specialty: str) -> Doctor:
        name = name.strip()
        specialty = specialty.strip()
        if not name:
            raise ValidationError("doctor name is required")
        if not specialty:
            raise ValidationError("specialty is required")
        return self._doctors.add(name, specialty)

    def register_patient(self, name: str, email: str, phone: str) -> Patient:
        name = name.strip()
        email = email.strip()
        phone = phone.strip()
        if not name:
            raise ValidationError("patient name is required")
        if not EMAIL_PATTERN.match(email):
            raise ValidationError(f"invalid email: {email!r}")
        if not (phone.isdigit() and len(phone) == PHONE_DIGITS):
            raise ValidationError(f"phone must be {PHONE_DIGITS} digits")
        if self._patients.find_by_email(email) is not None:
            raise DuplicatePatient(email)
        return self._patients.add(name, email, phone)
