class ScrynumError(Exception):
    """Base error for all SDK-raised exceptions."""

    def __init__(self, message, status_code=None, body=None):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


class AuthenticationError(ScrynumError):
    """Missing or invalid API key (HTTP 401)."""


class PaymentRequiredError(ScrynumError):
    """Wallet balance (and bonus credits) exhausted (HTTP 402).

    `balance_micros` / `bonus_micros` mirror the matching response fields
    so callers can show the user their real remaining balance without
    re-parsing `body`.
    """

    def __init__(self, message, status_code=None, body=None):
        super().__init__(message, status_code, body)
        body = body or {}
        self.balance_micros = body.get("balance_micros")
        self.bonus_micros = body.get("bonus_micros")


class ForbiddenError(ScrynumError):
    """Plan does not allow this request (HTTP 403) — e.g. search mode,
    filter count, batch size, or export limits exceeded for the caller's
    plan."""


class NotFoundError(ScrynumError):
    """Requested resource does not exist (HTTP 404)."""


class ValidationError(ScrynumError):
    """Request was rejected before billing/forwarding (HTTP 400)."""
