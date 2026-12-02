"""HTTP layer only: routing and exception -> status code mapping."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import service
from app.models import AppointmentResponse, BookingRequest

app = FastAPI(title="Appointment Booking")


def _error(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"error": code, "message": message})


@app.exception_handler(service.ConflictError)
async def _conflict(_, exc: service.ConflictError) -> JSONResponse:
    return _error(409, "conflict", str(exc))


@app.exception_handler(service.NotFoundError)
async def _not_found(_, exc: service.NotFoundError) -> JSONResponse:
    return _error(404, "not_found", f"appointment {exc} not found")


@app.exception_handler(service.AlreadyCancelledError)
async def _already(_, exc: service.AlreadyCancelledError) -> JSONResponse:
    return _error(409, "already_cancelled", f"appointment {exc} is already cancelled")


@app.post("/appointments", status_code=201, response_model=AppointmentResponse)
def create_appointment(req: BookingRequest):
    return service.book(req)


@app.post("/appointments/{appointment_id}/cancel", response_model=AppointmentResponse)
def cancel_appointment(appointment_id: str):
    return service.cancel(appointment_id)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
