# Python standards
- Python 3.11+, application code in Python only.
- Type hints on every function signature.
- Layering: `models.py` (validation), `store.py` (state + lock), `service.py` (business logic), `main.py` (HTTP only). No business logic in `main.py`.
- Domain errors are exceptions defined in `service.py`; `main.py` maps them to HTTP codes. No bare `except:`.
- No abstract base classes, factories, or plugin layers.
- Use `logging`, never `print`.
