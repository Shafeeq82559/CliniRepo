"""Exceptions raised by the clinic system."""


class ClinicError(Exception):
    """Base class for all clinic errors."""


class ValidationError(ClinicError):
    """Input is missing or not in an accepted format."""


class NotFound(ClinicError):
    """A requested record does not exist."""


class DoctorNotFound(NotFound):
    """No doctor with the given id."""


class PatientNotFound(NotFound):
    """No patient with the given id."""


class AppointmentNotFound(NotFound):
    """No appointment with the given id."""


class DuplicatePatient(ClinicError):
    """A patient with this email is already registered."""


class SlotUnavailable(ClinicError):
    """The doctor already has an appointment in this slot."""


class AppointmentNotActive(ClinicError):
    """The appointment is not in the BOOKED state."""
