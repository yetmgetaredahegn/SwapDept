import hashlib
import hmac
import time
from urllib.parse import parse_qsl

from django.conf import settings


def verify_telegram_init_data(init_data: str) -> dict:
    if not settings.TELEGRAM_BOT_TOKEN:
        raise ValueError("Missing TELEGRAM_BOT_TOKEN")

    data = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = data.pop("hash", None)

    if not received_hash:
        raise ValueError("Missing hash")

    check_string = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
    secret_key = hashlib.sha256(settings.TELEGRAM_BOT_TOKEN.encode()).digest()

    calculated_hash = hmac.new(
        secret_key, check_string.encode(), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise ValueError("Invalid Telegram signature")

    auth_date = data.get("auth_date")
    if not auth_date:
        raise ValueError("Missing auth_date")

    try:
        auth_date_int = int(auth_date)
    except (TypeError, ValueError):
        raise ValueError("Invalid auth_date")

    if int(time.time()) - auth_date_int > 300:
        raise ValueError("Telegram auth expired")

    return data
