import os
import hmac

from fastapi import APIRouter, Query, HTTPException, Request
from fastapi.responses import PlainTextResponse


router = APIRouter(
    prefix="/webhook",
    tags=["WhatsApp"]
)


@router.get("")
def verify_whatsapp_webhook(
    mode: str = Query(None, alias="hub.mode"),
    token: str = Query(None, alias="hub.verify_token"),
    challenge: str = Query(None, alias="hub.challenge")
):
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN")

    if not verify_token:
        raise HTTPException(
            status_code=500,
            detail="WhatsApp verification is not configured"
        )

    if (
        mode == "subscribe"
        and token
        and hmac.compare_digest(token, verify_token)
        and challenge
    ):
        return PlainTextResponse(content=challenge)

    raise HTTPException(
        status_code=403,
        detail="Webhook verification failed"
    )

@router.post("")
async def receive_whatsapp_webhook(request: Request):
    import hashlib
    import json

    app_secret = os.getenv("WHATSAPP_APP_SECRET")

    if not app_secret:
        raise HTTPException(
            status_code=500,
            detail="WhatsApp app secret is not configured"
        )

    signature = request.headers.get("X-Hub-Signature-256")

    if not signature:
        raise HTTPException(
            status_code=403,
            detail="Missing webhook signature"
        )

    body = await request.body()

    expected_signature = "sha256=" + hmac.new(
        app_secret.encode("utf-8"),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(signature, expected_signature):
        raise HTTPException(
            status_code=403,
            detail="Invalid webhook signature"
        )

    try:
        json.loads(body)
    except (ValueError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid JSON payload"
        )

    return {"status": "received"}
