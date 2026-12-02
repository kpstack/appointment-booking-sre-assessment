"""In-memory appointment storage. The lock guards a single process only."""

import threading

from app.models import Appointment


class Store:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.appointments: dict[str, Appointment] = {}

    def reset(self) -> None:
        with self.lock:
            self.appointments.clear()


store = Store()
