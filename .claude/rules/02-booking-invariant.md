# Booking invariant
A provider cannot have two overlapping ACTIVE appointments.
- Overlap (half-open intervals `[start, end)`): `existing.start < requested.end AND requested.start < existing.end`.
- Only appointments with the same `provider_id` are compared.
- Only `ACTIVE` appointments are compared; `CANCELLED` ones are kept but ignored.
- Adjacent intervals (one ends exactly when the next starts) are allowed.
- The conflict check and the insert happen inside ONE `with store.lock:` block. Cancellation mutates state under the same lock.
- All times are timezone-aware and normalised to UTC before comparison or storage.
- Do not change this rule.
