#!/usr/bin/env python3
"""
send_whatsapp.py

Send a WhatsApp message using Twilio's WhatsApp API.

Requirements:
  pip install twilio python-dotenv

Usage (recommended: set env variables):
  export TWILIO_ACCOUNT_SID="ACxxxx..."
  export TWILIO_AUTH_TOKEN="your_auth_token"
  export FROM_WHATSAPP="whatsapp:+14155238886"    # Twilio Sandbox number or your Twilio WA number
  export TO_PHONE="+919876543210"                 # Recipient in E.164 format (no "whatsapp:" prefix)
  export MESSAGE="Hello from Python via WhatsApp!"

  python send_whatsapp.py

Or pass args:
  python send_whatsapp.py --to "+919876543210" --body "Hello!" --from_ "whatsapp:+14155238886"

Notes:
 - For testing, Twilio provides a WhatsApp sandbox (you must join the sandbox from your phone).
 - For production, apply for WhatsApp Business or use Twilio's WhatsApp-enabled numbers.
"""

import os
import argparse
import sys

def send_whatsapp_via_twilio(account_sid, auth_token, from_whatsapp, to_phone, body, media_url=None):
    try:
        from twilio.rest import Client
    except Exception as e:
        raise SystemExit("Twilio library required. Install with: pip install twilio") from e

    client = Client(account_sid, auth_token)

    to_whatsapp = f"whatsapp:{to_phone}" if not to_phone.startswith("whatsapp:") else to_phone

    message_kwargs = {"body": body, "from_": from_whatsapp, "to": to_whatsapp}
    if media_url:
        message_kwargs["media_url"] = [media_url]

    msg = client.messages.create(**message_kwargs)
    return msg.sid, msg.status

def parse_args():
    p = argparse.ArgumentParser(description="Send WhatsApp message using Twilio.")
    p.add_argument("--to", help="Destination phone number in E.164 format (e.g. +919876543210)")
    p.add_argument("--body", help="Message body text")
    p.add_argument("--from_", dest="from_whatsapp", help="Sender WhatsApp (e.g. whatsapp:+14155238886)")
    p.add_argument("--media", dest="media_url", help="Optional media URL to send (image/video)")
    return p.parse_args()

def main():
    args = parse_args()

    account_sid = os.getenv("TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN")

    from_whatsapp = args.from_whatsapp or os.getenv("FROM_WHATSAPP", "whatsapp:+14155238886")
    to_phone = args.to or os.getenv("TO_PHONE")
    body = args.body or os.getenv("MESSAGE")

    media_url = args.media or os.getenv("MEDIA_URL")

    missing = []
    if not account_sid:
        missing.append("TWILIO_ACCOUNT_SID")
    if not auth_token:
        missing.append("TWILIO_AUTH_TOKEN")
    if not to_phone:
        missing.append("TO_PHONE (or --to)")
    if not body and not media_url:
        missing.append("MESSAGE (or --body) or MEDIA_URL (or --media)")

    if missing:
        print("Missing required configuration:", ", ".join(missing))
        sys.exit(1)

    # Ensure from_whatsapp starts with 'whatsapp:' prefix
    if not from_whatsapp.startswith("whatsapp:"):
        from_whatsapp = "whatsapp:" + from_whatsapp

    try:
        sid, status = send_whatsapp_via_twilio(account_sid, auth_token, from_whatsapp, to_phone, body or "", media_url)
        print(f"Message sent. SID={sid} Status={status}")
    except Exception as e:
        print("Failed to send message:", str(e))
        sys.exit(2)

if __name__ == "__main__":
    main()
