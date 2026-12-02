"""Data access. Each repository owns the SQL for one table."""

from __future__ import annotations

import sqlite3
from datetime import date, datetime, time, timedelta

from clinic.errors import AppointmentNotFound, DoctorNotFound, PatientNotFound
from clinic.models import Appointment, AppointmentStatus, Doctor, Patient


def to_db(value: datetime) -> str:
    return value.isoformat(timespec="minutes")


def from_db(value: str) -> datetime:
    return datetime.fromisoformat(value)


class DoctorRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add(self, name: str, specialty: str) -> Doctor:
        cur = self._conn.execute(
            "INSERT INTO doctors (name, specialty) VALUES (?, ?)", (name, specialty)
        )
        self._conn.commit()
        return Doctor(id=cur.lastrowid, name=name, specialty=specialty)

    def get(self, doctor_id: int) -> Doctor:
        row = self._conn.execute(
            "SELECT id, name, specialty FROM doctors WHERE id = ?", (doctor_id,)
        ).fetchone()
        if row is None:
            raise DoctorNotFound(doctor_id)
        return Doctor(id=row["id"], name=row["name"], specialty=row["specialty"])

    def all(self) -> list[Doctor]:
        rows = self._conn.execute("SELECT id, name, specialty FROM doctors ORDER BY name").fetchall()
        return [Doctor(id=r["id"], name=r["name"], specialty=r["specialty"]) for r in rows]


class PatientRepository:
    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add(self, name: str, email: str, phone: str) -> Patient:
        cur = self._conn.execute(
            "INSERT INTO patients (name, email, phone) VALUES (?, ?, ?)", (name, email.lower(), phone)
        )
        self._conn.commit()
        return Patient(id=cur.lastrowid, name=name, email=email.lower(), phone=phone)

    def get(self, patient_id: int) -> Patient:
        row = self._conn.execute(
            "SELECT id, name, email, phone FROM patients WHERE id = ?", (patient_id,)
        ).fetchone()
        if row is None:
            raise PatientNotFound(patient_id)
        return self._to_patient(row)

    def find_by_email(self, email: str) -> Patient | None:
        row = self._conn.execute(
            "SELECT id, name, email, phone FROM patients WHERE email = ?", (email.lower(),)
        ).fetchone()
        return self._to_patient(row) if row else None

    @staticmethod
    def _to_patient(row: sqlite3.Row) -> Patient:
        return Patient(id=row["id"], name=row["name"], email=row["email"], phone=row["phone"])


class AppointmentRepository:
    _COLUMNS = "id, doctor_id, patient_id, starts_at, ends_at, status, created_at"

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def add(
        self,
        doctor_id: int,
        patient_id: int,
        starts_at: datetime,
        ends_at: datetime,
        created_at: datetime,
    ) -> Appointment:
        cur = self._conn.execute(
            "INSERT INTO appointments (doctor_id, patient_id, starts_at, ends_at, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                doctor_id,
                patient_id,
                to_db(starts_at),
                to_db(ends_at),
                AppointmentStatus.BOOKED.value,
                to_db(created_at),
            ),
        )
        self._conn.commit()
        return self.get(cur.lastrowid)

    def get(self, appointment_id: int) -> Appointment:
        row = self._conn.execute(
            f"SELECT {self._COLUMNS} FROM appointments WHERE id = ?", (appointment_id,)
        ).fetchone()
        if row is None:
            raise AppointmentNotFound(appointment_id)
        return self._to_appointment(row)

    def set_status(self, appointment_id: int, status: AppointmentStatus) -> Appointment:
        self._conn.execute(
            "UPDATE appointments SET status = ? WHERE id = ?", (status.value, appointment_id)
        )
        self._conn.commit()
        return self.get(appointment_id)

    def for_doctor_on(self, doctor_id: int, day: date) -> list[Appointment]:
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)
        rows = self._conn.execute(
            f"SELECT {self._COLUMNS} FROM appointments "
            "WHERE doctor_id = ? AND starts_at >= ? AND starts_at < ? ORDER BY starts_at",
            (doctor_id, to_db(start), to_db(end)),
        ).fetchall()
        return [self._to_appointment(r) for r in rows]

    def for_patient(self, patient_id: int) -> list[Appointment]:
        rows = self._conn.execute(
            f"SELECT {self._COLUMNS} FROM appointments WHERE patient_id = ? ORDER BY starts_at",
            (patient_id,),
        ).fetchall()
        return [self._to_appointment(r) for r in rows]

    def doctor_has_booking_at(self, doctor_id: int, starts_at: datetime) -> bool:
        row = self._conn.execute(
            "SELECT 1 FROM appointments WHERE doctor_id = ? AND starts_at = ? AND status = ?",
            (doctor_id, to_db(starts_at), AppointmentStatus.BOOKED.value),
        ).fetchone()
        return row is not None

    @staticmethod
    def _to_appointment(row: sqlite3.Row) -> Appointment:
        return Appointment(
            id=row["id"],
            doctor_id=row["doctor_id"],
            patient_id=row["patient_id"],
            starts_at=from_db(row["starts_at"]),
            ends_at=from_db(row["ends_at"]),
            status=AppointmentStatus(row["status"]),
            created_at=from_db(row["created_at"]),
        )
