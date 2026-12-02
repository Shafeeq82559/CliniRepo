"""Wires the database, repositories and services together."""

from __future__ import annotations

import sqlite3

from clinic.db import connect
from clinic.repositories import AppointmentRepository, DoctorRepository, PatientRepository
from clinic.services.booking import BookingService
from clinic.services.registration import RegistrationService
from clinic.services.reports import ReportService


class Clinic:
    """Entry point used by the API layer and by tests."""

    def __init__(self, conn: sqlite3.Connection) -> None:
        self.conn = conn
        self.doctors = DoctorRepository(conn)
        self.patients = PatientRepository(conn)
        self.appointments = AppointmentRepository(conn)
        self.registration = RegistrationService(self.doctors, self.patients)
        self.booking = BookingService(self.doctors, self.patients, self.appointments)
        self.reports = ReportService(self.doctors, self.patients, self.booking)

    @classmethod
    def create(cls, path: str = ":memory:") -> "Clinic":
        return cls(connect(path))

    def close(self) -> None:
        self.conn.close()
