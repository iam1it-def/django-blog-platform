"""Signed, expiring tokens for email confirmation and password reset.

Uses Django's ``TimestampSigner`` so tokens are stateless — no extra table is
needed and expiry is enforced on read.
"""
from django.conf import settings
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

_EMAIL_CONFIRM_SALT = "accounts.email-confirm"
_PASSWORD_RESET_SALT = "accounts.password-reset"


def _signer(salt: str) -> TimestampSigner:
    return TimestampSigner(salt=salt)


def make_email_confirm_token(user_id: int) -> str:
    return _signer(_EMAIL_CONFIRM_SALT).sign(str(user_id))


def make_password_reset_token(user_id: int) -> str:
    return _signer(_PASSWORD_RESET_SALT).sign(str(user_id))


def _read(token: str, salt: str):
    max_age = settings.EMAIL_TOKEN_TTL_HOURS * 3600
    try:
        return int(_signer(salt).unsign(token, max_age=max_age))
    except (BadSignature, SignatureExpired, ValueError):
        return None


def read_email_confirm_token(token: str):
    return _read(token, _EMAIL_CONFIRM_SALT)


def read_password_reset_token(token: str):
    return _read(token, _PASSWORD_RESET_SALT)
