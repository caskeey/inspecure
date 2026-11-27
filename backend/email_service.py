import base64
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import config


def send_email(to, subject, html, text="", attachments=None, bcc=None):
    if not config.RESEND_API_KEY:
        raise RuntimeError("RESEND_API_KEY belum diatur")
    if not config.EMAIL_FROM:
        raise RuntimeError("EMAIL_FROM belum diatur")

    payload = {
        "from": f"{config.EMAIL_SENDER_NAME} <{config.EMAIL_FROM}>",
        "to": to if isinstance(to, list) else [to],
        "subject": subject,
        "html": html,
    }

    if text:
        payload["text"] = text
    if bcc:
        payload["bcc"] = bcc
    if attachments:
        payload["attachments"] = attachments

    request = Request(
        "https://api.resend.com/emails",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {config.RESEND_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "INSPECURE-Mailer/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Resend menolak email: {detail}") from error
    except URLError as error:
        raise RuntimeError(f"Gagal menghubungi Resend: {error}") from error