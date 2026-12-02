"""Booking business logic. Check-and-insert and cancel run under store.lock."""

import logging
import uuid

from app.models import Appointment, BookingRequest, Status
from app.store import Store
from app.store import store as default_store

log = logging.getLogger(__name__)


class NotFoundError(Exception):
    pass


class AlreadyCancelledError(Exception):
    pass


class ConflictError(Exception):
    pass


def _overlaps(a: Appointment, req: BookingRequest) -> bool:
    return a.start_time < req.end_time and req.start_time < a.end_time


def book(req: BookingRequest, store: Store = default_store) -> Appointment:
    with store.lock:
        for a in store.appointments.values():
            if a.provider_id == req.provider_id and a.status is Status.ACTIVE and _overlaps(a, req):
                log.info("conflict provider=%s with=%s", req.provider_id, a.id)
                raise ConflictError(f"overlaps active appointment {a.id}")
        appt = Appointment(str(uuid.uuid4()), req.provider_id, req.start_time, req.end_time)
        store.appointments[appt.id] = appt
        log.info("booked %s provider=%s", appt.id, appt.provider_id)
        return appt


def cancel(appointment_id: str, store: Store = default_store) -> Appointment:
    with store.lock:
        appt = store.appointments.get(appointment_id)
        if appt is None:
            raise NotFoundError(appointment_id)
        if appt.status is Status.CANCELLED:
            raise AlreadyCancelledError(appointment_id)
        appt.status = Status.CANCELLED
        log.info("cancelled %s", appointment_id)
        return appt
