# clinic-booking

Appointment booking for a small multi-doctor clinic. Plain Python 3.10+ and SQLite, no runtime dependencies.

## Run the tests

```powershell
python -m pip install pytest
python -m pytest
```

## Layout

```
clinic/
  app.py              Clinic: wires the database, repositories and services
  db.py               SQLite connection and schema
  models.py           Doctor, Patient, Appointment, AppointmentStatus
  errors.py           Exceptions
  repositories.py     SQL for each table
  services/
    registration.py   Register doctors and patients
    booking.py        Book, cancel, complete, schedules
    reports.py        Daily schedule report
tests/
BRD.md                Business requirements (v2)
```

## Conventions

- The code never reads the system clock. Callers pass `now` explicitly.
- Times are stored in SQLite as ISO strings (`2026-03-04T10:00`).
- Errors subclass `clinic.errors.ClinicError`.
