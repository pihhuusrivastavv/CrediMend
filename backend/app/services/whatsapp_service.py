
import os
import re

import httpx

from dotenv import load_dotenv

load_dotenv()


class WhatsAppAPIError(Exception):
    """Raised when WhatsApp API request fails."""
    pass


async def send_text_message(
    recipient_phone: str,
    message: str
):
    # Read credentials from environment variables
    phone_number_id = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
    access_token = os.getenv("WHATSAPP_ACCESS_TOKEN")
    api_version = os.getenv("WHATSAPP_API_VERSION")

    # Check required credentials
    if not phone_number_id or not access_token or not api_version:
        raise WhatsAppAPIError(
            "WhatsApp configuration is incomplete"
        )

    # Validate API version format
    if not re.fullmatch(r"v\d+\.\d+", api_version):
        raise WhatsAppAPIError(
            "Invalid WhatsApp API version"
        )

    # Basic phone number validation
    recipient_phone = re.sub(
        r"[\s()+-]",
        "",
        recipient_phone
    )

    if not recipient_phone.isdigit() or not 8 <= len(recipient_phone) <= 15:
        raise WhatsAppAPIError(
            "Invalid recipient phone number"
        )

    # Validate message
    if not message or not message.strip():
        raise WhatsAppAPIError(
            "Message cannot be empty"
        )

    if len(message) > 4096:
        raise WhatsAppAPIError(
            "Message exceeds 4096 characters"
        )

    # Meta Graph API endpoint
    url = (
        f"https://graph.facebook.com/"
        f"{api_version}/{phone_number_id}/messages"
    )

    # Request headers
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # WhatsApp text message payload
    payload = {
        "messaging_product": "whatsapp",
        "recipient_type": "individual",
        "to": recipient_phone,
        "type": "text",
        "text": {
            "preview_url": False,
            "body": message
        }
    }

    # Send request to Meta
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload
            )

        # Handle unsuccessful HTTP responses
        if not response.is_success:
            try:
                error_data = response.json()
                error_message = error_data.get(
                    "error", {}
                ).get("message", "WhatsApp API request failed")
            except (ValueError, AttributeError):
                error_message = "WhatsApp API request failed"

            raise WhatsAppAPIError(
                f"WhatsApp API error ({response.status_code}): "
                f"{error_message}"
            )

        # Read successful response
        return response.json()

    except httpx.RequestError:
        raise WhatsAppAPIError(
            "Unable to connect to WhatsApp API"
        ) from None

    except ValueError:
        raise WhatsAppAPIError(
            "Invalid response received from WhatsApp API"
        ) from None
